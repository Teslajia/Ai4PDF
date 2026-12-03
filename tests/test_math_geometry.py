import io
from types import SimpleNamespace

import pymupdf as fitz
import pytest
from PIL import Image

from app import extract
from pdf_geometry import visible_images
from structured_text import extension_glyphs,join_rows,math_tex
from translation_policy import build_policy,formula_line,page_policy,line_key


def radical_pdf(size=10,wrapped=False):
    pdf=fitz.open();page=pdf.new_page(width=600,height=800)
    prefix='The normalization initializes the variance using a scale of 1/'
    page.insert_text((45,100),prefix,fontname='tiro',fontsize=size)
    x=45+fitz.get_text_length(prefix,fontname='tiro',fontsize=size)
    y=100
    if wrapped:x=45;y+=size*1.3
    page.insert_text((x,y-size*.8),'X',fontname='symb',fontsize=size)
    stream=page.get_contents()[-1]
    pdf.update_stream(stream,pdf.xref_stream(stream).replace(b'<58>',b'<d6>'))
    font=next(f[0] for f in page.get_fonts() if f[4]=='symb')
    cmap=pdf.get_new_xref();pdf.update_object(cmap,'<<>>')
    pdf.update_stream(cmap,b'/CIDInit /ProcSet findresource begin 12 dict begin begincmap '
                      b'/CMapType 2 def 1 begincodespacerange <00> <FF> endcodespacerange '
                      b'1 beginbfchar <D6> <221A> endbfchar endcmap CMapName currentdict /CMap defineresource pop end end')
    pdf.xref_set_key(font,'ToUnicode',f'{cmap} 0 R')
    root=next(s for b in page.get_text('dict')['blocks'] for l in b.get('lines',[]) for s in l['spans'] if s['text']=='√')
    end=root['bbox'][2];width=fitz.get_text_length('2',fontname='tiit',fontsize=size)
    page.draw_line((end,y-size*.82),(end+width,y-size*.82),width=.3)
    page.insert_text((end,y),'2',fontname='tiit',fontsize=size)
    page.insert_text((end+width+2,y),' to preserve all the following explanation.',fontname='tiro',fontsize=size)
    page.insert_text((45,y+size*1.3),'The complete paragraph must remain readable and translatable.',fontname='tiro',fontsize=size)
    page.insert_text((45,220),'Another independent paragraph stays separate from the expression.',fontname='tiro',fontsize=size)
    return pdf


@pytest.mark.parametrize('size',[8,10,12])
@pytest.mark.parametrize('wrapped',[False,True])
def test_radical_roof_joins_the_operand_to_prose(size,wrapped):
    with radical_pdf(size,wrapped) as pdf:
        fresh,_=extract(pdf,with_lines=True)
        policy=build_policy(pdf,fresh,fresh)
        paragraphs=[p for p in policy['structuredParagraphs'] if p['translatable']]
        body=next(p for p in paragraphs if r'\sqrt{2}' in p['translationSource'])
        assert 'preserve all the following explanation' in body['translationSource']
        assert 'Another independent' not in body['translationSource']
        assert not any(p['translationSource'].strip() in ('√','2') for p in paragraphs)


@pytest.mark.parametrize('unicode_map',[False,True])
def test_legacy_extension_glyphs_require_font_encoding_evidence(unicode_map):
    font=b'/Encoding 256 array dup 112 /radicalbig put dup 2 /bracketleftbig put currentfile eexec'
    doc=SimpleNamespace(extract_font=lambda _:('CMEX10','pfa','Type1',font),
                        xref_get_key=lambda *_:('xref','10 0 R') if unicode_map else ('null','null'))
    page=SimpleNamespace(parent=doc,get_fonts=lambda:[(1,'pfa','Type1','ABC+CMEX10')])
    mapping=extension_glyphs(page)
    assert mapping==({} if unicode_map else {('CMEX10','p'):'√',('CMEX10','\x02'):'['})
    assert ('Times','p') not in mapping and ('CMEX10','q') not in mapping


def test_nested_scripts_survive_fraction_operand_serialization():
    def t(c,x,y,size):return {'tex':c,'origin':(x,y),'size':size}
    assert math_tex([t('f(',0,100,6),t('z',5,100,6),t('0',8,101.2,4),t(')',10,100,6)])=='f(z_{0})'
    assert join_rows([r'The value \(a=(b+\)',r'\(c)\) is preserved.'])==r'The value \(a=(b+c)\) is preserved.'
    assert join_rows([r'\(x\)',r'\(y\)'])==r'\(x\) \(y\)'


def test_bold_matrix_variables_do_not_turn_bold_prose_into_math():
    line=lambda spans:{'spans':[{'text':text,'font':font,'size':10} for text,font in spans]}
    assert formula_line(line([('ℜ','CMSY10'),('(','CMR10'),('W','CMBX10'),('∗','CMSY10'),('h','CMBX10'),(')','CMR10')]))
    assert not formula_line(line([('Our method preserves the following complete explanation','CMBX10')]))


@pytest.mark.parametrize('rotation',[0,90,180,270])
def test_clipped_images_do_not_cover_caption_or_following_prose(rotation):
    with fitz.open() as source,fitz.open() as pdf:
        data=io.BytesIO();Image.new('RGB',(100,100),'blue').save(data,format='PNG')
        source.new_page(width=400,height=400).insert_image(fitz.Rect(0,0,400,400),stream=data.getvalue())
        page=pdf.new_page(width=600,height=800)
        page.show_pdf_page(fitz.Rect(80,100,320,300),source,0,clip=fitz.Rect(80,60,320,260))
        page.insert_text((80,325),'Figure 1: A clipped illustration with a long caption.',fontsize=10)
        page.insert_text((80,338),'Every line in this explanation must remain available for translation.',fontsize=10)
        page.set_rotation(rotation)
        boxes=list(visible_images(page))
        assert len(boxes)==1 and list(boxes[0])==pytest.approx([80,100,320,300],abs=.02)
        lines,kinds,_=page_policy(page)
        assert all(kinds[line_key(l)]=='text' for l in lines if 'caption' in line_key(l)[1] or 'explanation' in line_key(l)[1])


def test_small_label_between_visible_panels_remains_part_of_artwork():
    with fitz.open() as pdf:
        page=pdf.new_page(width=600,height=800)
        image=io.BytesIO();Image.new('RGB',(80,80),'blue').save(image,format='PNG')
        for y in (80,175):page.insert_image(fitz.Rect(100,y,200,y+80),stream=image.getvalue())
        page.insert_text((120,169),'Original HSI',fontsize=7,fontname='hebo')
        page.insert_text((100,280),'Figure 1: An overview of the proposed architecture.',fontsize=10)
        page.insert_text((100,305),'The following independent prose must remain available.',fontsize=10)
        lines,kinds,_=page_policy(page)
        assert kinds[next(line_key(l) for l in lines if line_key(l)[1]=='Original HSI')]=='figure'
        assert all(kinds[line_key(l)]=='text' for l in lines if 'following' in line_key(l)[1] or 'Figure 1:' in line_key(l)[1])
