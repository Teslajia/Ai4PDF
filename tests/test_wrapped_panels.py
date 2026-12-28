"""Captions and artwork in the middle of otherwise full-width prose."""
import pymupdf as fitz
import pytest

from extraction import extract
from translation_policy import build_policy, line_key, page_policy


def example(page, right, caption=True):
    x, body = (360, 50) if right else (50, 250)
    for y in (91, 160):
        page.draw_line((x,y), (x+185,y))
    page.insert_text((body,105), '1 INTRODUCTION', fontsize=12)
    for i,value in enumerate(('Question: Choose an option', 'Options:', 'A. yes    B. no', 'C. one    D. two', 'Answer: D')):
        page.insert_text((x+5,105+12*i), value, fontname='cour', fontsize=9)
    if caption:
        page.insert_text((x,175), 'Figure 1. Example question.', fontsize=10)
    for y in (127,141,155,169):
        page.insert_text((body,y), 'The main paragraph wraps around an example.', fontsize=10)
    page.insert_text((50,194), 'This sentence continues across the entire page below the example and belongs to the main text.', fontsize=11)


@pytest.mark.parametrize('right,rotation', [(True,0), (False,0), (True,90)])
def test_wrapped_text_figure_in_same_block_as_title(right, rotation):
    with fitz.open() as pdf:
        page = pdf.new_page(width=600, height=800)
        example(page,right)
        page.set_rotation(rotation)
        fresh,_ = extract(pdf,with_lines=True)
        policy = build_policy(pdf,fresh,fresh)
        figures = [r for r in policy['pages'][0]['regions'] if r['kind']=='figure']
        assert len(figures)==1
        box = fitz.Rect(figures[0]['bbox'])
        assert box.x0 == pytest.approx(360 if right else 50, abs=2)
        assert box.y0 <= 92 and 159 <= box.y1 < 165
        sources = [v['translationSource'] for v in policy['paragraphs'].values() if v['translatable']]
        assert '1 INTRODUCTION' in sources
        joined = ' '.join(sources)
        assert 'Question:' not in joined and 'Answer:' not in joined and 'Options:' not in joined
        assert 'Figure 1.' in joined and 'continues across' in joined and joined.count('wraps around')==4


def test_rules_without_a_caption_do_not_hide_an_example():
    with fitz.open() as pdf:
        page = pdf.new_page(width=600,height=800)
        example(page,True,caption=False)
        lines,kinds,regions = page_policy(page)
        assert not any(r['kind']=='figure' for r in regions)
        assert any('Question:' in line_key(l)[1] and kinds[line_key(l)]=='text' for l in lines)


def grid(page,x,top,ruled):
    if ruled:
        for y in (top,top+17,top+66):
            page.draw_line((x,y),(x+170,y))
    for i,row in enumerate((('Name','Speed','Score'),('Red','24','16'),('Blue','28','13'),('Green','33','17'))):
        for j,value in enumerate(row):
            page.insert_text((x+4+j*60,top+13+i*16),value,fontsize=9)


@pytest.mark.parametrize('right,ruled', [(True,True),(False,True),(True,False),(False,False)])
def test_single_column_wrapped_table_does_not_take_the_body(right,ruled):
    with fitz.open() as pdf:
        page = pdf.new_page(width=600,height=800)
        x,body = (370,50) if right else (50,245)
        page.insert_text((x,100),'Table 1. Measured values.',fontsize=10)
        grid(page,x,112,ruled)
        for y in (125,141,157,173):
            page.insert_text((body,y),'The model uses 3 different layers in the final stage.',fontsize=10)
        page.insert_text((50,204),'Following paragraph continues across the entire page.',fontsize=11)
        lines,kinds,regions = page_policy(page)
        tables = [fitz.Rect(r['bodyBbox']) for r in regions if r['kind']=='table']
        assert len(tables)==1 and x-2<=tables[0].x0 and tables[0].x1<=x+172
        for line in lines:
            key = line_key(line)
            assert kinds[key] == ('text' if key[1].startswith(('Table 1.', 'The model', 'Following')) else 'table'),key


def test_adjacent_tables_keep_their_own_captions():
    with fitz.open() as pdf:
        page = pdf.new_page(width=600,height=800)
        for index,y in enumerate((100,205),1):
            page.insert_text((60,y),f'Table {index}. Performance.',fontsize=10)
            grid(page,60,y+12,True)
        _,_,regions = page_policy(page)
        bodies = [fitz.Rect(r['bodyBbox']) for r in regions if r['kind']=='table']
        assert len(bodies)==2
        assert bodies[0].y1<205 and bodies[1].y0>205


def test_one_caption_spanning_two_grids_preserves_both():
    with fitz.open() as pdf:
        page = pdf.new_page(width=600,height=800)
        page.insert_text((60,100),'Table 1. Measured values for the first experiment (left) and the second experiment (right).',fontsize=11)
        for x in (60,305):
            grid(page,x,112,True)
        lines,kinds,_ = page_policy(page)
        assert all(kinds[line_key(l)]=='table' for l in lines if not line_key(l)[1].startswith('Table'))
