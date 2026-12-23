import io
import json
import time

import pymupdf as fitz
from playwright.sync_api import expect

import app as server
from analysis import Analysis
from pdf_geometry import geometry_cache, table_options, visible_drawings
from test_app import client, upload
from test_browser import browser, services, select_text
from test_table_captions import table_pdf


def background(client, raw):
    response = client.post('/api/documents?background=1', data={'file':(io.BytesIO(raw), 'test.pdf')})
    assert response.status_code == 200, response.json
    return response.json


def test_first_read_cancel_reopen_and_retry_with_annotations(client, monkeypatch):
    raw = (server.ROOT/'static/sample.pdf').read_bytes()
    manager = Analysis(server)
    monkeypatch.setattr(server, 'analysis', manager)
    with manager.slot:
        d = background(client, raw)
        path = server.folder(d['id'])
        job = manager.jobs[path]
        url = '/api/documents/'+d['id']
        assert d['analysis']['status'] == 'queued' and d['paragraphs'] == []
        assert background(client, raw)['analysis']['id'] == job.token
        assert client.get(url+'/pdf').data == raw
        assert client.patch(url+'/state', json={'page':2}).status_code == 200
        note = dict(page=1, text='Reading', kind='highlight', color='#123456',
                    rects=[[.1, .1, .2, .03]], quads=[[60,720,100,720,60,710,100,710]])
        assert client.post(url+'/annotations', json=note).status_code == 200
        assert client.get(url+'/export').data.startswith(b'%PDF')
        assert client.post(url+'/analysis/cancel', json={'id':job.token}).json['status'] == 'cancelled'
    assert job.done.wait(5)
    assert not (path/'translation-policy.json').exists()
    restarted = Analysis(server)
    monkeypatch.setattr(server, 'analysis', restarted)
    assert client.get(url+'?background=1').json['analysis']['status'] == 'cancelled'
    with restarted.slot:
        new_job = client.post(url+'/analysis').json['analysis']
        assert new_job['id'] != job.token
        assert client.post(url+'/analysis/cancel', json={'id':job.token}).json['status'] == 'queued'
        metadata = server.basic_doc(d['id'])
        server.write_json(path/'document.json',dict(metadata,title='Changed while analysing'))
    assert restarted.jobs[path].done.wait(20)
    assert client.get(url+'/analysis').json['status'] == 'ready'
    loaded = client.get(url+'?background=1').json
    assert 'analysis' not in loaded and loaded['paragraphs']
    assert loaded['title'] == 'Changed while analysing'
    assert loaded['state']['page'] == 2 and loaded['state']['annotations'][0]['color'] == '#123456'
    assert client.get(url+'/pdf').data == raw


def test_shutdown_interrupts_running_job_and_recovers_next_launch(client, monkeypatch):
    manager = Analysis(server)
    monkeypatch.setattr(server, 'analysis', manager)
    with fitz.open() as pdf:
        for i in range(80):
            pdf.new_page().insert_text((50,80),f'Paragraph on page {i+1} of an interrupted document.')
        raw = pdf.tobytes()
    doc = background(client, raw)
    path = server.folder(doc['id'])
    job = manager.jobs[path]
    deadline = time.monotonic()+5
    while job.status == 'queued' and time.monotonic() < deadline:
        time.sleep(.01)
    assert job.status == 'running'
    manager.shutdown()
    assert job.done.wait(5) and job.status == 'cancelled'
    assert json.loads((path/'document.json').read_bytes())['analysisPending']
    fresh = Analysis(server)
    monkeypatch.setattr(server, 'analysis', fresh)
    assert background(client, raw)['analysis']['id'] != job.token
    assert fresh.jobs[path].done.wait(20)
    assert fresh.jobs[path].status == 'ready'
    assert len(server.basic_doc(doc['id'])['paragraphs']) == 80


def test_only_rebuild_missing_cache(client):
    doc = upload(client)
    path = server.folder(doc['id'])
    policy = path/'translation-policy.json'
    before = policy.stat().st_mtime_ns
    url = '/api/documents/'+doc['id']
    assert client.get(url+'?background=1').json['analysis']
    assert server.analysis.jobs[path].done.wait(15)
    assert client.get(url+'?background=1').json['paragraphs'] == doc['paragraphs']
    assert policy.stat().st_mtime_ns == before
    assert client.get(url+'/layout').json['pages'] and client.get(url+'/references').status_code == 200


def test_dense_curves_preserve_table_edges_and_drawing_bounds(monkeypatch):
    with fitz.open(stream=table_pdf(), filetype='pdf') as pdf, geometry_cache(pdf):
        page = pdf[0]
        expected = [t.bbox for t in page.find_tables().tables]
        assert expected
        # Many separate curves, followed by a filled/stroked path and a rule.
        stream = pdf.get_new_xref()
        pdf.update_object(stream, '<<>>')
        curve = b'12 12 m 14 16 20 18 22 20 c '
        pdf.update_stream(stream, b'q '+((curve*500+b'f\n')*101)+b' Q')
        page.wrap_contents()
        pdf.xref_set_key(page.xref, 'Contents', '['+' '.join(f'{x} 0 R' for x in page.get_contents()+[stream])+']')
        page.draw_rect((30,30,45,45), fill=(.1,.2,.3))
        page.draw_line((31,52),(38,52))
        def no_expansion(*args, **kwargs):
            raise AssertionError('full paths must not be materialized')
        monkeypatch.setattr(fitz.Page, 'get_drawings', no_expansion)
        options = table_options(page)
        assert options['paths'] and len(options['paths']) < 200
        assert [t.bbox for t in page.find_tables(**options).tables] == expected
        drawings = list(visible_drawings(page))
        assert any(d['type']=='fs' and d['rect']==fitz.Rect(30,30,45,45) for d in drawings)
        assert any(d['type']=='s' and d['rect'].height==0 for d in drawings)
        assert all('items' not in d for d in drawings)
        assert drawings == list(visible_drawings(pdf[0]))


def test_browser_reads_and_annotates_before_analysis_then_retries(browser, services):
    base, _, calls = services
    page = browser.new_page(viewport={'width':1280,'height':900})
    errors = []
    page.on('pageerror', lambda e:errors.append(str(e)))
    page.goto(base)
    with server.analysis.slot:
        page.locator('#open-sample').click()
        expect(page.locator('#pages .textLayer span').first).to_be_visible(timeout=20000)
        expect(page.locator('#analysis-action')).to_have_text('取消分析')
        expect(page.locator('#translation-tab')).to_be_disabled()
        select_text(page,'Reading a research paper')
        page.locator('#highlight-selection').click()
        expect(page.locator('#annotation-count')).to_have_text('1')
        page.locator('#next').click()
        page.locator('#analysis-action').click()
        expect(page.locator('#analysis-action')).to_have_text('重新分析')
        page.locator('#analysis-action').click()
        expect(page.locator('#analysis-action')).to_have_text('取消分析')
    expect(page.locator('#analysis-status')).to_be_hidden(timeout=20000)
    expect(page.locator('#page-number')).to_have_value('2')
    expect(page.locator('#annotation-count')).to_have_text('1')
    page.locator('#translation-tab').click()
    expect(page.locator('.bilingual-page')).to_have_count(3)
    assert not errors and not calls['translation'] and not calls['chat']
    page.close()
