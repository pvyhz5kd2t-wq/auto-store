"""Run after pages_build.py with Playwright WebKit installed."""
import json
import threading
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright
from test_site import Quiet


def check_gallery(page):
    page.locator('dialog img').evaluate('(img) => img.decode()')
    assert page.evaluate("""() => {
        const d = document.querySelector('dialog[open]');
        const inside = el => {
            const r = el.getBoundingClientRect();
            return r.left >= 0 && r.right <= innerWidth + 0.5 &&
                   r.top >= 0 && r.bottom <= innerHeight + 0.5;
        };
        return d && d.scrollWidth <= d.clientWidth && inside(d) &&
            inside(d.querySelector('.close')) && inside(d.querySelector('img')) &&
            d.querySelectorAll('button').length === 1 &&
            d.querySelector('img').src === document.querySelector('.zoom img').src;
    }"""), (page.url, page.viewport_size)


def run():
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory='dist')) as server, sync_playwright() as pw:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = f'http://127.0.0.1:{server.server_port}/'
        browser = pw.webkit.launch()
        page = browser.new_page(**pw.devices['iPhone 13'])
        page.set_default_timeout(5000)
        items = json.loads(Path('source/catalog.json').read_text())
        for item in items:
            page.goto(base + 'prodotti/' + item['id'] + '/')
            page.locator('.zoom').first.tap()
            assert page.locator('dialog img').get_attribute('src').endswith('/'+item['id']+'.webp')
            for width, height in [(320,568),(375,667),(390,844),(430,932),(844,390),(568,320),(768,1024),(1366,768)]:
                page.set_viewport_size(dict(width=width, height=height))
                page.evaluate('() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))')
                check_gallery(page)
            page.locator('dialog .close').tap()
            assert not page.is_visible('dialog')
            page.set_viewport_size(dict(width=390, height=844))
        print(browser.version, len(items), 'products OK')
        browser.close()
        server.shutdown()


if __name__ == '__main__':
    run()
