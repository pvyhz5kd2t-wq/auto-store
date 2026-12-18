"""Audit the local Pages build for AUTO STORE with network requests blocked."""
from urllib.parse import parse_qs, urlsplit
from pathlib import Path
import json
from playwright.sync_api import sync_playwright

root = Path('dist')
origin = 'https://auto-store-ex0.pages.dev'
items = json.loads(Path('source/catalog.json').read_text())
active = {p['url'] for p in items if not p.get('review_guide')}
held = [p['id'] for p in items if p.get('review_guide')]
assert (len(items), len(active), len(held)) == (28, 25, 3)
files = [p for p in root.rglob('*') if p.is_file()]
largest = max(p.stat().st_size for p in files)
assert len(files) <= 20000 and largest <= 25*1024**2
pages = list(root.rglob('index.html'))
assert len(pages) == 55
assert 'Referrer-Policy: no-referrer' in (root/'_headers').read_text()
seen = set()
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium')
    ctx = browser.new_context(service_workers='block')
    ctx.route('**/*', lambda route: route.abort())
    page = ctx.new_page()
    for path in pages:
        source = path.read_text()
        assert 'In qualità di Affiliato Amazon io ricevo un guadagno dagli acquisti idonei.' in source, path
        page.set_content(source)
        assert page.locator('link[rel=canonical]').get_attribute('href') == origin + '/' + path.relative_to(root).as_posix()[:-10], path
        links = page.locator('a[href*="amazon.it"]').evaluate_all(
            '''els => els.map(a => [a.href, a.rel, a.referrerPolicy, a.previousElementSibling?.textContent])''')
        for url, rel, policy, label in links:
            assert url in active and parse_qs(urlsplit(url).query).get('tag') == ['autostoreital-21'], url
            assert {'sponsored','noopener'} <= set(rel.split()) and 'noreferrer' not in rel.split()
            assert policy == 'strict-origin' and label == 'Pubblicità · Link affiliato'
            seen.add(url)
    browser.close()
assert seen == active
print(len(files), largest, len(seen), held)
