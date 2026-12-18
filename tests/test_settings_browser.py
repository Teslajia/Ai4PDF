import pytest
from playwright.sync_api import expect

from test_browser import browser, services
from test_chat_images_browser import setup


def test_tray_link_checks_once_without_install_or_download(browser, services):
    page = browser.new_page(viewport={'width': 480, 'height': 560})
    actions = []

    def updates(route):
        if route.request.method == 'POST':
            actions.append(route.request.url)
        route.fulfill(json={'currentVersion': '1.2.0', 'state': 'current' if actions else 'idle',
                            'canInstall': True, 'downloaded': 0})

    page.route('**/api/updates**', updates)
    base = services[0]
    page.goto(base + '/#check-updates')
    expect(page.locator('#update-status')).to_have_text('当前已是最新版本。')
    expect(page.locator('#update-check')).to_be_in_viewport()
    expect(page.locator('#settings-dialog .close-dialog')).to_be_in_viewport()
    assert page.url == base + '/'
    page.reload()
    expect(page.locator('#startup-status')).to_be_hidden()
    expect(page.locator('#settings-dialog')).to_be_hidden()
    assert actions == [base + '/api/updates/check']
    page.close()


@pytest.mark.parametrize('rollback', [False, True])
def test_restart_survives_settings_close_and_temporary_outage(browser, services, rollback):
    page = browser.new_page()
    probes = []
    page.route('**/api/updates**', lambda route: route.fulfill(json={
        'currentVersion': '1.2.0', 'canInstall': True, 'release': {'version': '1.2.1', 'isNew': True},
        'downloaded': 100, 'state': 'installing' if route.request.method == 'POST' else 'ready'}))

    def health(route):
        probes.append(True)
        if len(probes) == 1:
            route.abort()
        else:
            route.fulfill(json={'application': 'Ai4PDF', 'version': '1.2.0' if rollback else '1.2.1'})

    page.route('**/api/health', health)
    page.goto(services[0])
    page.locator('#settings').click()
    page.locator('#update-install').click()
    expect(page.locator('#update-restart-dialog')).to_be_visible()
    expect(page.locator('#settings-dialog')).to_be_hidden()
    if rollback:
        expect(page.locator('#update-return')).to_be_visible(timeout=15000)
        expect(page.locator('#update-restart-status')).to_contain_text('原版本已重新启动')
        assert len(probes) == 3
    else:
        page.wait_for_event('load', timeout=15000)
        assert page.evaluate("performance.getEntriesByType('navigation')[0].type") == 'reload'
        expect(page.locator('#startup-status')).to_be_hidden()
        expect(page.locator('#update-restart-dialog')).to_be_hidden()
        assert len(probes) == 2
    page.close()


def test_fixed_close_button_and_font_settings_without_model(browser, services):
    page = browser.new_page()
    page.goto(services[0])
    page.locator('#settings').click()
    close = page.locator('#settings-dialog .close-dialog')
    form = page.locator('#settings-form')
    for width, height in [(1440, 900), (390, 710), (620, 350)]:
        page.set_viewport_size({'width': width, 'height': height})
        form.evaluate('e=>e.scrollTop=0')
        initial = close.bounding_box()
        assert form.evaluate('e=>{e.scrollTop=e.scrollHeight;return e.scrollTop>0 && e.scrollWidth<=e.clientWidth}')
        assert close.bounding_box() == initial
        expect(close).to_be_in_viewport()
        expect(page.locator('#settings-form button[type=submit]')).to_be_in_viewport()
    page.locator('#font-assistant').press('End')
    expect(page.locator('#question')).to_have_css('font-size', '19.2px')
    page.locator('#font-toolbar').press('End')
    page.locator('#font-sidebar').press('End')
    expect(page.locator('#note-text')).to_have_css('font-size', '19.2px')
    close.click()
    page.reload()
    page.locator('#settings').click()
    expect(page.locator('#font-assistant')).to_have_value('160')
    expect(page.locator('#font-toolbar')).to_have_value('125')
    expect(page.locator('#font-translation')).to_have_value('100')
    expect(page.locator('#font-source')).to_have_value('100')
    expect(page.locator('#pdf-tab')).to_have_css('font-size', '12.5px')
    page.locator('#font-reset').click()
    expect(page.locator('#question')).to_have_css('font-size', '12px')
    assert set(page.evaluate("Object.values(JSON.parse(localStorage.getItem('paperdesk.fontSizes')))")) == {100}
    assert page.evaluate("localStorage.getItem('paperdesk.config')") is None
    page.close()


def test_bilingual_translation_only_and_chat_scale_independently(browser, services):
    base, model, calls = services
    calls['translationText'] = r'含公式 \(E=mc^2\) 的译文。'
    page = browser.new_page(viewport={'width': 1440, 'height': 940})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    setup(page, base, model)
    page.locator('#question').fill('请总结')
    page.locator('#send').click()
    answer = page.locator('.message .content').last
    expect(answer).to_contain_text('核心观点')
    page.locator('#translation-tab').click()
    page.locator('#translation-display').select_option('text')
    page.locator('.retry').first.click()
    text = page.locator('.translated-text:has(.katex)').first
    expect(text).to_be_visible()
    source = page.locator('.original-text').first
    def size(node):
        return node.evaluate('e=>parseFloat(getComputedStyle(e).fontSize)')
    before, math = size(text), size(text.locator('.katex'))
    page.locator('#settings').click()
    page.locator('#font-translation').press('End')
    assert size(text) == pytest.approx(before * 1.6)
    assert size(text.locator('.katex')) == pytest.approx(math * 1.6)
    assert size(source) == 15 and size(answer) == 12
    page.locator('#font-assistant').press('End')
    page.locator('#font-source').press('Home')
    assert size(source) == 12 and size(answer) == pytest.approx(19.2)
    page.locator('#settings-dialog .close-dialog').click()
    page.locator('#translated-tab').click()
    expect(text).to_be_visible()
    assert size(text) == pytest.approx(24)
    page.locator('#translation-tab').click()
    page.locator('#translation-display').select_option('layout')
    expect(page.locator('.layout-translations .translated-text .katex').first).to_be_visible()
    assert size(text) == pytest.approx(before * 1.6)
    assert not errors and calls['translation'] == 1
    page.close()
