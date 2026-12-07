import io
import json
import re
from unittest.mock import patch

import pymupdf as fitz
import pytest

import app as server
from structured_text import protect_formulas,restore_formulas
from test_app import client


def fraction_pdf(two_columns=False,adjacent_formula=False,paragraph_gap=39):
    pdf=fitz.open();p=pdf.new_page(width=600,height=800)
    # Number/title in separate spans; the two physical headings must not be prose.
    p.insert_text((45,90),'3',fontname='tibo',fontsize=14)
    p.insert_text((65,90),'Method',fontname='tibo',fontsize=14)
    p.insert_text((45,108),'3.1',fontname='tibo',fontsize=12)
    p.insert_text((72,108),'Framework',fontname='tibo',fontsize=12)
    p.insert_text((45,124),'Our method takes a low resolution input image of size',fontname='tiro',fontsize=10)
    p.insert_text((45,138),'R',fontname='tiit',fontsize=10)
    # PDF object order is intentionally not reading order. Fractions are drawn
    # above the main baseline and interrupted across multiple raw text blocks.
    p.insert_text((54,131.7),'H',fontname='tiit',fontsize=5)
    p.insert_text((55,136.8),'s',fontname='tiit',fontsize=5)
    p.draw_line((54,132.7),(58,132.7),width=.3)
    p.insert_text((60,134.4),'×',fontname='tiro',fontsize=7)
    p.insert_text((67,131.7),'W',fontname='tiit',fontsize=5)
    p.insert_text((68,136.8),'s',fontname='tiit',fontsize=5)
    p.draw_line((67,132.7),(72,132.7),width=.3)
    p.insert_text((74,134.4),'×',fontname='tiro',fontsize=7)
    p.insert_text((80,134.4),'C',fontname='tiit',fontsize=7)
    if adjacent_formula:p.insert_text((105,138),'Q',fontname='tiit',fontsize=10)
    p.insert_text((120 if adjacent_formula else 92,138),'and predicts a high resolution output image.',fontname='tiro',fontsize=10)
    p.insert_text((45,151),'The spectral information and spatial details remain consistent.',fontname='tiro',fontsize=10)
    # A nearby independent sentence must not be merged into this paragraph.
    p.insert_text((45,151+paragraph_gap),'Another paragraph explains the next stage of the method.',fontname='tiro',fontsize=10)
    if two_columns:
        p.insert_textbox(fitz.Rect(320,113,570,185),'Neighboring column must remain separate. Its independent explanation contains no part of the mathematical expression in the other column.',fontname='tiro',fontsize=10)
    data=pdf.tobytes();pdf.close();return data


def upload(client,two_columns=False):
    d=client.post('/api/documents',data={'file':(io.BytesIO(fraction_pdf(two_columns)),'fraction.pdf')}).json
    return d,f"/api/documents/{d['id']}"


def spanning_fraction_pdf(size=10):
    pdf=fitz.open();scale=size/10;page=pdf.new_page(width=600*scale,height=800*scale)
    def text(x,y,value,font='tiro',ratio=1):
        page.insert_text((x*scale,y*scale),value,fontname=font,fontsize=size*ratio)
    # Short independent paragraphs establish a gutter. The later full-width
    # prose must still own a fraction at its right margin, across that gutter.
    text(45,80,'Left column describes another independent method.')
    text(330,100,'Right column explains a different independent method.')
    text(45,200,'The normalization procedure scales the input using the inverse of the covariance matrix')
    text(399,200,'V','tiit')
    text(406,196.4,'-','symb',.7)
    text(413,193.7,'1','tiit',.5)
    page.draw_line((413*scale,194.7*scale),(416*scale,194.7*scale),width=.3*scale)
    text(413,198.8,'2','tiit',.5)
    text(45,211,'to preserve the variance across all principal components of the original input.')
    text(45,245,'A separate paragraph explains the subsequent independent operation.')
    data=pdf.tobytes();pdf.close();return data


@pytest.mark.parametrize('size',[8,10,12])
def test_fraction_on_spanning_row_is_not_split_at_gutter(client,size):
    d=client.post('/api/documents',data={'file':(io.BytesIO(spanning_fraction_pdf(size)),'spanning.pdf')}).json
    ps=d['translationParagraphs'];body=next(p for p in ps if 'The normalization procedure' in p['text'])
    assert body.get('structured')
    assert r'V^{-\frac{1}{2}}' in body['translationSource']
    assert 'to preserve the variance' in body['text']
    assert len(body['sourceParagraphIds'])==2
    assert all(s not in body['text'] for s in ('Left column','Right column','A separate paragraph'))
    assert not any(p['id'] in body['sourceParagraphIds'] for p in ps)
    layout=client.get(f"/api/documents/{d['id']}/layout").json
    ids=[pid for page in layout['pages'] for row in page['rows'] for column in row['columns'] for tile in column for pid in tile['paragraphIds']]
    assert ids.count(body['id'])==1


def test_spanning_row_does_not_capture_outside_scripts_or_merge_columns():
    from structured_text import raw_lines,visual_rows,plain
    with fitz.open() as pdf:
        page=pdf.new_page(width=600,height=800)
        page.insert_text((45,100),'A full width sentence describes a normalization procedure with an inline expression.',fontname='tiro',fontsize=10)
        # Both sides of a full-width row are eligible, but not its outside margin
        # or another line. These are geometry checks, not equation-name rules.
        for x,y,label in ((60,96,'1'),(380,96,'2'),(20,96,'3'),(380,76,'4')):
            page.insert_text((x,y),label,fontname='tiit',fontsize=5)
        left='A left column explanation ends near the gutter.'
        page.insert_text((294-fitz.get_text_length(left,fontname='tiro',fontsize=10),200),left,fontname='tiro',fontsize=10)
        page.insert_text((330,200),'A separate right column explanation.',fontname='tiro',fontsize=10)
        page.insert_text((304,196),'5',fontname='tiit',fontsize=5)
        rows=visual_rows(raw_lines(page),10,300)
        full=next(row for row in rows if any('full width' in plain(line) for line in row['lines']))
        assert {plain(line) for line in full['lines'] if len(plain(line))==1}=={'1','2'}
        left=next(row for row in rows if any('left column' in plain(line) for line in row['lines']))
        right=next(row for row in rows if any('right column' in plain(line) for line in row['lines']))
        assert left is not right and left['column']==0 and right['column']==1
        assert all(plain(line)!='5' for row in (left,right) for line in row['lines'])


@pytest.mark.parametrize('skip',[False,True])
def test_refresh_old_policy_preserves_records_and_manual_edits(client,skip):
    d=client.post('/api/documents',data={'file':(io.BytesIO(spanning_fraction_pdf()),'spanning.pdf')}).json
    base=f"/api/documents/{d['id']}";folder=server.folder(d['id'])
    body=next(p for p in d['translationParagraphs'] if 'The normalization procedure' in p['text'])
    old_id=body['sourceParagraphIds'][0]
    state=server.state(d['id']);state['translations']['简体中文:'+old_id]='Saved partial translation'
    state['annotations']=[{'id':'old-note','paragraphId':old_id,'note':'Keep my annotation'}]
    server.write_json(folder/'state.json',state)
    cache=json.loads((folder/'translation-policy.json').read_text(encoding='utf-8'))
    cache['version']=9;cache['structuredParagraphs']=d['paragraphs']
    server.write_json(folder/'translation-policy.json',cache)
    before={name:(folder/name).read_bytes() for name in ('original.pdf','document.json','state.json')}
    refreshed=client.get(base).json
    assert body in refreshed['translationParagraphs']
    assert all((folder/name).read_bytes()==value for name,value in before.items())
    edit=client.get(base+'/layout/pages/1').json
    line=next(line for line in edit['lines'] if line['paragraphId']==body['id'])
    x=(line['rect'][0]+line['rect'][2])/2;y=(line['rect'][1]+line['rect'][3])/2
    block=next(b for b in edit['blocks'] if b['rect'][0]<=x<b['rect'][2] and b['rect'][1]<=y<b['rect'][3])
    block['text']='My explicitly edited paragraph';block['skip']=skip;block['regroup']=True
    saved=client.put(base+'/layout/pages/1',json={'revision':edit['revision'],'blocks':edit['blocks']})
    assert saved.status_code==200,saved.json
    manual=(folder/'manual-layout.json').read_bytes()
    cache=json.loads((folder/'translation-policy.json').read_text(encoding='utf-8'));cache['version']=9
    server.write_json(folder/'translation-policy.json',cache)
    reopened=client.get(base).json
    assert any(p['translationSource']=='My explicitly edited paragraph' for p in reopened['translationParagraphs']) is not skip
    assert (folder/'manual-layout.json').read_bytes()==manual
    assert all((folder/name).read_bytes()==value for name,value in before.items())


@pytest.mark.parametrize('two_columns',[False,True])
def test_inline_fractions_are_whole_and_headings_separate_without_losing_prose(client,two_columns):
    d,base=upload(client,two_columns)
    ps=d.get('translationParagraphs',d['paragraphs'])
    body=next(p for p in ps if 'Our method' in p['text'])
    assert body.get('structured'),ps
    assert r'R^{\frac{H}{s}\times \frac{W}{s}\times C}' in body['text']
    assert 'and predicts a high resolution output image.' in body['text']
    assert 'Another paragraph' not in body['text']
    assert 'Neighboring column' not in body['text']
    assert not any(p['text'].strip() in ('H','s','W','s × W') and p['translatable'] for p in ps)
    headings=[p for p in ps if p.get('headingLevel')]
    assert [(p['text'],p['headingLevel']) for p in headings]==[('3 Method',2),('3.1 Framework',3)]
    layout=client.get(base+'/layout').json
    tiles=[t for page in layout['pages'] for row in page['rows'] for col in row['columns'] for t in col]
    ids=[pid for t in tiles for pid in t['paragraphIds']]
    assert len(ids)==len(set(ids)) and body['id'] in ids
    assert all(h['id'] in ids for h in headings)
    assert sum(fitz.Rect(t['rect']).get_area() for t in tiles)==pytest.approx(600*800)


@pytest.mark.parametrize('gap',[16,18,21])
def test_repaired_formula_owners_keep_a_true_paragraph_gap(client,gap):
    d=client.post('/api/documents',data={'file':(io.BytesIO(fraction_pdf(paragraph_gap=gap)),'gap.pdf')}).json
    body=next(p for p in d['translationParagraphs'] if 'Our method' in p['text'])
    following=next(p for p in d['translationParagraphs'] if 'Another paragraph' in p['text'])
    assert body['id']!=following['id']
    assert r'R^{\frac{H}{s}\times \frac{W}{s}\times C}' in body['text']
    assert 'The spectral information' in body['text'] and 'Another paragraph' not in body['text']
    assert following['text']=='Another paragraph explains the next stage of the method.'


def test_old_records_retained_and_formulas_restored_before_saving(client):
    d,base=upload(client);path=server.folder(d['id'])
    body=next(p for p in d['translationParagraphs'] if 'Our method' in p['text'])
    s=server.state(d['id']);s['translations']['简体中文:'+body['sourceParagraphIds'][0]]='Old partial translation'
    s['annotations']=[{'id':'old-note','note':'Keep my note','paragraphId':body['sourceParagraphIds'][0]}]
    server.write_json(path/'state.json',s)
    before={name:(path/name).read_bytes() for name in ('original.pdf','document.json','state.json')}
    reopened=client.get(base).json
    assert reopened['state']==s
    assert {name:(path/name).read_bytes() for name in before}==before
    def translated(_,messages):
        source=messages[-1]['content']
        assert r'\frac' not in source
        tokens=re.findall(r'AI4PDF_MATH_[a-f0-9]+_\d+',source)
        assert len(tokens)==1
        return '完整译文，公式 '+tokens[0]+' 保持原貌。'
    with patch.object(server,'complete',side_effect=translated):
        response=client.post(base+'/translate',json={'paragraphId':body['id']})
        assert response.status_code==200,response.json
        assert r'\frac{H}{s}' in response.json['text'] and 'AI4PDF_MATH_' not in response.json['text']
    assert server.state(d['id'])['annotations']==s['annotations']
    saved=(path/'state.json').read_bytes()
    with patch.object(server,'complete',return_value='Model dropped the formula'):
        response=client.post(base+'/translate',json={'paragraphId':body['id'],'force':True})
        assert response.status_code==400
    assert (path/'state.json').read_bytes()==saved


def test_formula_tokens_validate_missing_and_duplicates():
    source,formulas=protect_formulas(r'The image \(M\in R^{H\times W}\) has value \(x_0\).')
    assert restore_formulas(source,formulas)==r'The image \(M\in R^{H\times W}\) has value \(x_0\).'
    token=next(iter(formulas))
    for text in (source.replace(token,''),source+token):
        with pytest.raises(ValueError):restore_formulas(text,formulas)
    for left,right in ((r'\(',r'\)'),('$','$'),('`','`')):
        assert restore_formulas(source.replace(token,left+token+right),formulas)==restore_formulas(source,formulas)
    many=' and '.join(r'\(x_{'+str(i)+r'}\)' for i in range(12))
    protected,formulas=protect_formulas(many)
    assert restore_formulas(protected,formulas)==many


@pytest.mark.parametrize('separator',['',' ','\n',',','，'])
def test_adjacent_formula_markers_roundtrip_without_word_boundaries(separator):
    source='before'+separator.join(r'\(x_{'+str(i)+r'}\)' for i in range(12))+'after'
    protected,formulas=protect_formulas(source)
    assert restore_formulas(protected,formulas)==source


@pytest.mark.parametrize('wrapper',[(r'\(',r'\)'),(r'\[',r'\]'),('$','$'),('$$','$$'),('`','`')])
def test_adjacent_markers_allow_harmless_markdown_formatting(wrapper):
    source=r'\(x_t=(1-t)x_0+tx_1,\)\(t\in[0,1].\)'
    protected,formulas=protect_formulas(source)
    left,right=wrapper
    output='译文 '+left+protected.replace('_',r'\_')+right+'，其他 `code_value` 保持不变。'
    assert restore_formulas(output,formulas)=='译文 '+source+'，其他 `code_value` 保持不变。'


def test_adjacent_markers_still_reject_missing_duplicate_and_changed_ids():
    source=r'\(x_0\)\(x_1\)'
    protected,formulas=protect_formulas(source);a,b=formulas
    unknown=a.rsplit('_',1)[0]+'_99'
    corrupted_nonce=a.replace(a.split('_')[2],'f'*12 if a.split('_')[2]!='f'*12 else '0'*12)
    for output in (protected.replace(a,''),a+a+b,protected.replace(b,a),protected.replace(a,unknown),protected+unknown,
                   protected.replace(a,a+'_2'),protected.replace(a,a+r'\_2'),protected.replace(a,corrupted_nonce)):
        with pytest.raises(ValueError):restore_formulas(output,formulas)


def test_adjacent_formulas_translate_save_and_reuse_without_changing_source(client):
    d=client.post('/api/documents',data={'file':(io.BytesIO(fraction_pdf(adjacent_formula=True)),'adjacent.pdf')}).json
    body=next(p for p in d['translationParagraphs'] if 'Our method' in p['text'])
    assert r'\)\(' in body['translationSource'],body
    base=f"/api/documents/{d['id']}";folder=server.folder(d['id'])
    before={name:(folder/name).read_bytes() for name in ('original.pdf','document.json')}
    def translated(_,messages):
        tokens=re.findall(r'AI4PDF_MATH_[a-f0-9]+_\d+',messages[-1]['content'])
        assert len(tokens)==2
        return '完整译文 '+''.join(tokens)+'。'
    with patch.object(server,'complete',side_effect=translated) as model:
        first=client.post(base+'/translate',json={'paragraphId':body['id']})
        assert first.status_code==200,first.json
        assert first.json['text'].count(r'\(')==2 and 'AI4PDF_MATH_' not in first.json['text']
        second=client.post(base+'/translate',json={'paragraphId':body['id']})
        assert second.json['cached'] and second.json['text']==first.json['text']
        assert model.call_count==1
    assert all((folder/name).read_bytes()==value for name,value in before.items())


def test_italic_citation_is_not_protected_as_math():
    from structured_text import raw_lines,visual_rows,row_text
    with fitz.open() as pdf:
        page=pdf.new_page()
        page.insert_text((50,100),'Smith ',fontname='tiro',fontsize=10)
        page.insert_text((77,100),'et',fontname='tiit',fontsize=10)
        page.insert_text((85,100),' al., 2025',fontname='tiro',fontsize=10)
        row=visual_rows(raw_lines(page),10,None)[0]
        text,_=row_text(row,[],10)
        assert text=='Smith et al., 2025'
        assert protect_formulas(text)[1]=={}


def test_manual_roundtrip_retains_recovered_formula_and_restores_automatic(client):
    d,base=upload(client)
    original=next(p for p in d['translationParagraphs'] if 'Our method' in p['text'])
    edit=client.get(base+'/layout/pages/1').json
    saved=client.put(base+'/layout/pages/1',json={'revision':edit['revision'],'blocks':edit['blocks']})
    assert saved.status_code==200,saved.json
    assert original in saved.json['translationParagraphs']
    reopened=client.get(base+'/layout/pages/1').json
    assert original in reopened['paragraphs']
    restored=client.delete(base+'/layout/pages/1',json={'revision':saved.json['manualRevision']})
    assert restored.status_code==200,restored.json
    assert original in restored.json['translationParagraphs']
