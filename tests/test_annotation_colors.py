import pymupdf as fitz
import pytest
from playwright.sync_api import expect

import app as server
from test_app import client, upload
from test_browser import browser, services, select_text, select_bilingual_text
from test_chat_images_browser import setup
from test_annotation_actions_browser import click_mark


def test_color_only_patch_validates_and_preserves_note_and_coordinates(client):
    url = '/api/documents/' + upload(client)['id']
    data = {'page': 1, 'kind': 'underline', 'note': 'Keep this text', 'rects': [[.1, .1, .3, .02]],
            'quads': [[60, 755, 220, 755, 60, 741, 220, 741]]}
    item = client.post(url + '/annotations', json=data).json
    path = url + '/annotations/' + item['id']
    for bad in [None, 42, [], '#ababab;opacity:0', '#abc', 'red']:
        assert client.patch(path, json={'color': bad, 'note': 'discard'}).status_code == 400
    assert client.get(url).json['state']['annotations'] == [item]
    assert client.patch(path, json={'color': '#0099FF'}).status_code == 200
    assert client.get(url).json['state']['annotations'] == [dict(item, color='#0099ff')]
    assert client.patch(path, json={'note': ''}).status_code == 200
    assert client.get(url).json['state']['annotations'] == [dict(item, color='#0099ff', note='')]
    with fitz.open(stream=client.get(url + '/export').data, filetype='pdf') as doc:
        page = doc[0]
        assert page.first_annot.colors['stroke'] == pytest.approx((0, .6, 1))


def custom_color(page, menu, color):
    page.locator(menu + ' .color-add').click()
    page.locator('#custom-color-hex').fill(color)
    expect(page.locator('#custom-color')).to_have_value('#' + color.lower().lstrip('#'))
    page.locator('#custom-color-form button[type=submit]').click()
    expect(page.locator('#custom-color-dialog')).to_be_hidden()


def test_edit_color_pink_custom_cancel_reopen_and_pdf_export(browser, services):
    base, _, _ = services
    page = browser.new_page(viewport={'width': 1440, 'height': 960})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(base)
    page.locator('#open-sample').click()
    expect(page.locator('#pages .textLayer span').first).to_be_visible(timeout=20000)
    expect(page.locator('#loading')).to_be_hidden()
    url = base + '/api/documents/' + page.evaluate("localStorage.getItem('paperdesk.last')")
    def saved():
        return page.request.get(url).json()['state']['annotations']
    select_text(page, 'Reading a research paper')
    page.locator('#annotation-color').click()
    menu = page.locator('#annotation-color-list')
    expect(menu.locator('.color-option')).to_have_count(4)
    pink = menu.locator('.color-option').last
    expect(pink).to_have_text('粉色')
    assert pink.evaluate("e=>getComputedStyle(e,'::before').backgroundColor") == 'rgb(237, 172, 184)'
    expect(menu).to_be_in_viewport(ratio=1)
    pink.click()
    assert page.evaluate('window.getSelection().toString().length') > 5
    page.locator('#note-selection').click()
    expect(page.locator('#note-color')).to_have_attribute('value', '#edacb8')
    page.locator('#note-text').fill('Keep the note')
    submit = page.locator('#note-form button[type=submit]')
    submit.click()
    expect(page.locator('#annotation-count')).to_have_text('1')
    first = saved()[0]
    assert first['color'] == '#edacb8'
    mark = '#pages .annotation-mark'
    click_mark(page, mark)
    page.locator('.annotation-quick-edit').click()
    page.locator('#note-color').click()
    expect(page.locator('#note-color-list [aria-pressed=true]')).to_have_text('粉色')
    page.screenshot(path=str(server.ROOT/'tmp'/'note-color-menu.png'))
    page.locator('#note-color-list .color-add').click()
    page.locator('#custom-color-hex').fill('#bad')
    page.locator('#custom-color-form [type=submit]').click()
    expect(page.locator('#custom-color-dialog')).to_be_visible()
    page.locator('#custom-color').fill('#123abc')
    expect(page.locator('#custom-color-hex')).to_have_value('#123ABC')
    page.locator('#custom-color-dialog .dialog-actions .close-dialog').click()
    expect(page.locator('#note-color')).to_have_attribute('value', '#edacb8')
    page.locator('#note-color').click()
    expect(page.locator('#note-color-list .color-option')).to_have_count(4)
    custom_color(page, '#note-color-list', '794BF5')
    expect(page.locator('#note-color')).to_have_attribute('value', '#794bf5')
    expect(page.locator('#note-text')).to_have_value('Keep the note')
    expect(page.locator('#note-quote')).to_have_css('border-left-color', 'rgb(121, 75, 245)')
    page.locator('#note-dialog .close-dialog').click()
    assert saved() == [first]
    page.locator('[data-drawer="annotations"]').click()
    page.locator('.annotation-card .edit').click()
    expect(page.locator('#note-color')).to_have_attribute('value', '#edacb8')
    page.locator('#note-color').click()
    page.locator('#note-color-list [value="#794bf5"]').click()
    submit.click()
    expect(page.locator('#note-dialog')).to_be_hidden()
    expect(page.locator(mark).first).to_have_css('background-color', 'rgb(121, 75, 245)')
    assert saved() == [dict(first, color='#794bf5')]
    with fitz.open(stream=page.request.get(url + '/export').body(), filetype='pdf') as pdf:
        pdf_page = pdf[0]
        assert pdf_page.first_annot.colors['stroke'] == pytest.approx([v / 255 for v in [121, 75, 245]])
    page.reload()
    expect(page.locator(mark).first).to_have_css('background-color', 'rgb(121, 75, 245)', timeout=15000)
    select_text(page, 'Reading a research paper')
    page.locator('#annotation-color').click()
    expect(menu.locator('[value="#794bf5"]')).to_have_count(1)
    custom_color(page, '#annotation-color-list', '#794bf5')
    page.locator('#annotation-color').click()
    expect(menu.locator('[value="#794bf5"]')).to_have_count(1)
    menu.locator('[value="#794bf5"]').click()
    page.locator('#underline-selection').click()
    expect(page.locator('#annotation-count')).to_have_text('2')
    assert saved()[1]['color'] == '#794bf5'
    assert not errors, errors
    page.close()


def test_translation_color_survives_layout_changes_and_long_palettes(browser, services):
    base, model, calls = services
    page = browser.new_page(viewport={'width': 1300, 'height': 930})
    doc_id = setup(page, base, model)
    page.evaluate("localStorage.setItem('paperdesk.annotationColors', JSON.stringify(Array.from({length:35},(_,i)=>'#9977'+(10+i))))")
    page.reload()
    page.locator('#translation-tab').click()
    page.locator('.retry').first.click()
    element = page.locator('.translated-text').first
    expect(element).to_contain_text('模拟译文', timeout=15000)
    pid = element.evaluate("el=>el.closest('.paragraph').dataset.paragraphId")
    target = f'#para-{pid} .translated-text'
    select_bilingual_text(page, target, 0, 12)
    page.locator('#annotation-color').click()
    custom_color(page, '#annotation-color-list', '#13AB76')
    page.locator('#underline-selection').click()
    expect(page.locator('#annotation-count')).to_have_text('1')
    mark = target + ' .annotation-mark'
    expect(page.locator(mark).first).to_have_css('border-bottom-color', 'rgb(19, 171, 118)')
    click_mark(page, mark)
    page.locator('.annotation-quick-edit').click()
    page.set_viewport_size({'width': 390, 'height': 600})
    page.locator('#note-color').click()
    menu = page.locator('#note-color-list')
    expect(menu).to_be_in_viewport(ratio=1)
    expect(menu.locator('[aria-pressed=true]')).to_be_in_viewport()
    expect(menu.locator('.color-add')).to_be_in_viewport()
    menu.locator('[value="#edacb8"]').click()
    page.locator('#note-text').fill('译文备注')
    page.locator('#note-form button[type=submit]').click()
    expect(page.locator('#note-dialog')).to_be_hidden()
    page.locator('#translated-tab').click()
    expect(page.locator(mark).first).to_have_css('border-bottom-color', 'rgb(237, 172, 184)')
    item = page.request.get(base + f'/api/documents/{doc_id}').json()['state']['annotations'][0]
    assert item['source'] == 'translation' and item['kind'] == 'underline'
    assert item['color'] == '#edacb8' and item['note'] == '译文备注'
    assert calls['translation'] == 1
    page.close()
