"""Run after pages_build.py with Playwright WebKit installed."""
import hashlib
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
            [...d.querySelectorAll('button')].every(inside) &&
            d.querySelectorAll('button').length === 3;
    }"""), (page.url, page.viewport_size)


def run():
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory='dist')) as server, sync_playwright() as pw:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = f'http://127.0.0.1:{server.server_port}/'
        browser = pw.webkit.launch()
        page = browser.new_page(**pw.devices['iPhone 13'])
        page.set_default_timeout(5000)
        items = json.loads(Path('source/catalog.json').read_text())
        fingerprints = set()
        for item in items:
            for suffix in ('', '-view2', '-view3', '-view4'):
                asset = Path('dist/assets') / (item['id'] + suffix + '.webp')
                digest = hashlib.sha256(asset.read_bytes()).digest()
                assert digest not in fingerprints, asset
                fingerprints.add(digest)
        assert len(fingerprints) == 112
        for item in items:
            page.goto(base + 'prodotti/' + item['id'] + '/')
            page.locator('.zoom').first.tap()
            assert page.locator('dialog img').get_attribute('src').endswith('/'+item['id']+'.webp')
            def verify(n):
                suffix = '.webp' if n == 1 else f'-view{n}.webp'
                image = page.locator('dialog img')
                assert image.count() == 1 and image.is_visible()
                assert image.get_attribute('src').endswith('/'+item['id']+suffix)
                assert page.locator('dialog output').inner_text() == f'{n}/4'
                assert item['title'] in image.get_attribute('alt')
                check_gallery(page)
                assert image.evaluate("(el) => el.naturalWidth >= 600 && el.naturalHeight === el.naturalWidth")

            verify(1)
            for n in [2,3,4,1]:
                page.locator('dialog .next').tap()
                verify(n)
            page.locator('dialog .prev').tap()
            verify(4)
            for dx,n in [(-100,1),(-100,2),(-100,3),(-100,4),(100,3),(100,2),(100,1),(100,4)]:
                page.locator('dialog img').evaluate("""(el, dx) => {
                    for (const [name,x] of [['touchstart',150],['touchend',150+dx]]) {
                        const e = new Event(name,{bubbles:true,cancelable:true});
                        e.touches = e.changedTouches = [{clientX:x,clientY:80}];
                        el.dispatchEvent(e);
                    }
                }""", dx)
                verify(n)
            page.touchscreen.tap(4,4)
            assert not page.is_visible('dialog')
            page.locator('.zoom').first.tap()
            verify(1)
            page.locator('dialog .prev').tap()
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
