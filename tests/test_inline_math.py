import io
import json
from unittest.mock import patch

import pymupdf as fitz
import pytest

import app as server
from inline_math import inline_math, translation_math_source


def span(text, x, y=100, size=10, font='CMMI10'):
    return dict(text=text, origin=(x,y), size=size, font=font, flags=0, bbox=(x,y-size,x+len(text)*size*.5,y+2))


def test_scripts_require_math_and_geometry_and_do_not_guess_plain_digits():
    lines=[{'spans':[span(' m',50),span('2',60,96,7,'CMR7')]},
           {'spans':[span(' G',50),span('b',60,101.5,7)]},
           {'spans':[span('▽',50,font='MSAM10'),span('h',55,101.5,7,'Times-Roman')]}]
    formulas=inline_math(lines,'size m2; method Gb; gradient ▽h')
    assert formulas==[{'plain':'m2','tex':'m^{2}'},{'plain':'Gb','tex':'G_{b}'},{'plain':'▽h','tex':r'\triangledown_{h}'}]
    assert translation_math_source('size m2; method Gb; gradient ▽h',formulas)==r'size \(m^{2}\); method \(G_{b}\); gradient \(\triangledown_{h}\)'
    assert inline_math(lines,'m2 m2')==[]  # Same spelling also occurs outside math.
    assert inline_math([{'spans':[span('m',50),span('2',55,100,10)]}],'m2')==[]
    assert inline_math([{'spans':[span('word',50,font='Times-Roman'),span('2',70,96,7)]}],'word2')==[]
    assert inline_math([{'spans':[span(' m',50),span('2',95,96,7)]}],'m2')==[]
    ambiguous=lines[:1]+[{'spans':[span(' m',50),span('2',60,101.5,7)]}]
    assert inline_math(ambiguous,'m2 and m2')==[]


def test_mixed_scripts_unicode_and_existing_tex_or_code_are_preserved():
    formulas=inline_math([{'spans':[span('x',50),span('abc',55,101.5,7),span('2',55,96,7)]}],'xabc2')
    assert formulas==[{'plain':'xabc2','tex':'x_{abc}^{2}'}]
    formulas=[{'plain':'m2','tex':'m^{2}'}]
    text=r'm2 xm2 m20 $m2$ \(m2\) `m2`'
    assert translation_math_source(text,formulas)==r'\(m^{2}\) xm2 m20 $m2$ \(m2\) `m2`'


def inline_pdf():
    pdf=fitz.open();p=pdf.new_page(width=600,height=800)
    p.insert_text((50,120),'We use an array of size ',fontname='tiro',fontsize=12)
    x=50+fitz.get_text_length('We use an array of size ',fontname='tiro',fontsize=12)
    p.insert_text((x,120),'m',fontname='tiit',fontsize=12)
    x+=fitz.get_text_length('m',fontname='tiit',fontsize=12)
    p.insert_text((x,116),'2',fontname='tiro',fontsize=8)
    p.insert_text((x+5,120),' to reconstruct the image.',fontname='tiro',fontsize=12)
    content=pdf.tobytes();pdf.close();return content


def test_cached_translation_keeps_ids_state_and_source_hash_but_new_requests_use_math(tmp_path,monkeypatch):
    monkeypatch.setattr(server,'DATA',tmp_path)
    c=server.app.test_client()
    d=c.post('/api/documents',data={'file':(io.BytesIO(inline_pdf()),'inline.pdf')}).json
    p=next(p for p in d['paragraphs'] if 'array' in p['text'])
    assert p['inlineMath']==[{'plain':'m2','tex':'m^{2}'}]
    assert 'm2' in p['text'] and p['translationSource']==p['text']
    saved=server.state(d['id']);key='简体中文:'+p['id']
    saved['translations'][key]='数组大小为 m2。'
    saved['annotations']=[{'id':'keep','note':'my note','paragraphId':p['id']}]
    path=server.folder(d['id']);server.write_json(path/'state.json',saved)
    old_policy=json.loads((path/'translation-policy.json').read_text(encoding='utf-8'))
    old_policy['version']=6
    for value in old_policy['paragraphs'].values():value.pop('inlineMath',None)
    server.write_json(path/'translation-policy.json',old_policy)
    before={name:(path/name).read_bytes() for name in ('state.json','document.json','original.pdf')}
    with patch.object(server,'complete',return_value=r'数组大小为 \(m^{2}\)。') as model:
        cached=c.post(f"/api/documents/{d['id']}/translate",json={'paragraphId':p['id']}).json
        assert cached['cached'] and cached['text']==saved['translations'][key]
        assert not model.called
        assert c.get(f"/api/documents/{d['id']}").json['state']==saved
        assert {name:(path/name).read_bytes() for name in before}==before
        fresh=c.post(f"/api/documents/{d['id']}/translate",json={'paragraphId':p['id'],'force':True}).json
        assert r'\(m^{2}\)' in model.call_args.args[1][1]['content']
        assert fresh['sourceHash']==p['translationSourceHash']
    assert server.state(d['id'])['annotations']==saved['annotations']

    # Explicit manual prose wins even if it contains an old flattened token.
    edit=c.get(f"/api/documents/{d['id']}/layout/pages/1").json
    block=next(b for b in edit['blocks'] if b['rect'][1] <= p['bbox'][1] < b['rect'][3])
    block['text']='m2 is the literal name of this dataset.'
    changed=c.put(f"/api/documents/{d['id']}/layout/pages/1",json={'revision':edit['revision'],'blocks':edit['blocks']})
    assert changed.status_code==200,changed.json
    manual=next(q for q in changed.json['translationParagraphs'] if q.get('manual'))
    assert manual['inlineMath']==[]
    with patch.object(server,'complete',return_value='data') as model:
        assert c.post(f"/api/documents/{d['id']}/translate",json={'paragraphId':manual['id']}).status_code==200
        assert model.call_args.args[1][1]['content']==block['text']


def test_version_badge_uses_full_runtime_version(monkeypatch):
    client=server.app.test_client();old=client.get('/')
    monkeypatch.setattr(server,'VERSION','12.34.56')
    response=client.get('/',headers={'If-None-Match':old.headers['ETag']})
    assert response.status_code==200 and response.headers['ETag']!=old.headers['ETag']
    text=response.get_data(as_text=True)
    assert '>V12.34.56</a>' in text and 'V12.34.56 · Teslajia GitHub' in text
    assert '__APP_VERSION__' not in text
