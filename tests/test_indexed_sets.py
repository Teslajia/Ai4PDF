import random

import pymupdf as fitz
import pytest

from structured_text import visual_rows,row_text
from translation_policy import formula_line


def span(text,x,y,size=10,font='NimbusRoman'):
    chars=[]
    for c in text:
        width=size*.45
        chars.append({'c':c,'origin':(x,y),'bbox':(x,y-size*.8,x+width,y+size*.2)})
        x+=width
    box=fitz.Rect(chars[0]['bbox'])
    for char in chars[1:]:box|=fitz.Rect(char['bbox'])
    return {'text':text,'font':font,'size':size,'flags':0,'origin':chars[0]['origin'],'bbox':list(box),'chars':chars}


def line(*spans):
    box=fitz.Rect(spans[0]['bbox'])
    for s in spans[1:]:box|=fitz.Rect(s['bbox'])
    return {'spans':list(spans),'bbox':list(box),'dir':(1,0)}


def indexed_lines(scale=1):
    s=lambda text,x,y,size=10,font='NimbusRoman':span(text,x*scale,y*scale,size*scale,font)
    return [
        line(s('The training dataset is defined by the indexed set ',108,100),
             s('D',335,100,font='CMSY10'),s('train',342,96.4,7,'CMR7'),
             s('={I',360,100,font='CMMI10'),s('train',374,96.4,7,'CMR7')),
        line(s('i',374,102.6,7,'CMMI7')),
        line(s(',L',391,100,font='CMMI10'),s('i',400,101.5,7,'CMMI7'),
             s('}',404,100,font='CMSY10'),s('N',409,96.4,7,'CMMI7')),
        line(s('i',409,102.6,7,'CMMI7'),s('=1',412.2,102.6,7,'CMR7'),s(', where the number is fixed.',420,100)),
    ]


@pytest.mark.parametrize('size',[8,10,12])
@pytest.mark.parametrize('gutter',[None,300])
def test_indexed_set_crossing_inferred_gutter_is_one_row(size,gutter):
    scale=size/10;lines=indexed_lines(scale)
    rows=visual_rows(lines,size,gutter*scale if gutter else None)
    assert len(rows)==1
    text,_=row_text(rows[0],[],size)
    train=''.join(r'\mathrm{'+c+'}' for c in 'train')
    assert r'I^{'+train+r'}_{i},L_{i}\}^{N}_{i=1}' in text
    assert text.count(r'\(')==text.count(r'\)')==1
    assert text.startswith('The training dataset') and text.endswith('where the number is fixed.')


@pytest.mark.parametrize('seed',[0,1,2])
def test_pdf_object_order_cannot_interleave_super_and_subscripts(seed):
    lines=indexed_lines();random.Random(seed).shuffle(lines)
    row=visual_rows(lines,10,None)[0]
    text,_=row_text(row,[],10)
    train=''.join(r'\mathrm{'+c+'}' for c in 'train')
    assert r'I^{'+train+r'}_{i}' in text
    assert r'I^{\mathrm{t}}_{i}^' not in text


def test_gutter_bridge_does_not_join_real_columns_or_other_baselines():
    lines=[line(span('Left column explains the method.',100,100)),
           line(span('Right column explains another method.',330,100)),
           line(span('A separate paragraph follows below.',108,130))]
    rows=visual_rows(lines,10,300)
    assert len(rows)==3
    assert all(len(row['lines'])==1 for row in rows)
    # A tight gap alone is not sufficient: ordinary adjacent prose is not math.
    a=line(span('Plain prose',250,100));b=line(span('Another explanation',a['bbox'][2]+.5,100))
    assert len(visual_rows([a,b],10,300))==2


def test_unknown_math_glyph_keeps_equation_fallback():
    equation=line(span('E',280,100,font='CMMI10'),span('\x00',285,100,font='CMEX10'))
    prose=line(span(', where the embedding is defined.',290,100))
    assert len(visual_rows([equation,prose],10,300))==2


@pytest.mark.parametrize('abbreviation',['i.e.','e.g.','i. e.'])
def test_explanatory_formula_continuation_remains_translatable(abbreviation):
    value=line(span('set, '+abbreviation+', ',108,100),span('C',155,100,font='CMSY10'),
               span('open',162,96.4,7,'CMR7'),span('=C+C',180,100,font='CMSY10'))
    assert not formula_line(value)
    assert formula_line(line(span('C=C+C',180,100,font='CMSY10')))
