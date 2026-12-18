"""Run with python3 test_site.py after building. Uses only the release archive."""
import json
import os
import shutil
import tempfile
import threading
import zipfile
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urljoin, urlparse
from xml.etree import ElementTree

from playwright.sync_api import sync_playwright

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

def check_site(root):
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet,directory=root))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{server.server_port}/'
    data = json.loads(Path('source/catalog.json').read_text())
    links = {p['url'] for p in data if not p.get('review_guide')}
    held = {p['url'] for p in data if p.get('review_guide')}
    assert len(links) + len(held) == 28
    assert len(pages := list(root.rglob('index.html'))) == 55
    seen = set()
    errors = []
    pages.sort()
    sitemap = {n.text for n in ElementTree.parse(root/'sitemap.xml').iter() if n.tag.endswith('}loc')}
    assert len(sitemap)==len(pages)-1
    sizes = [320,375,390,430,768,1366]
    with sync_playwright() as w:
        browser = w.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
        p = browser.new_page(has_touch=True)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('response',lambda r:errors.append(r.url) if r.status>=400 else None)
        p.on('request',lambda r:errors.append(r.url) if not r.url.startswith(base) else None)
        p.on('console',lambda m: errors.append(m.text) if m.type=='error' else None)
        titles=set()
        descriptions=set()
        canonicals=set()
        for path in pages:
            url = urljoin(base,str(path.parent.relative_to(root))+'/')
            p.goto(url)
            assert p.title() not in titles
            titles.add(p.title())
            assert p.locator('h1').count()==1
            desc=p.locator('meta[name=description]').get_attribute('content')
            assert desc and desc not in descriptions and len(desc)<=160, (url,desc)
            descriptions.add(desc)
            assert p.locator('meta[name=referrer]').get_attribute('content')=='no-referrer'
            policy=p.locator('meta[http-equiv="Content-Security-Policy"]').get_attribute('content')
            assert "default-src 'none'" in policy and 'unsafe-inline' not in policy
            assert not p.locator('a[target=_blank]:not([rel~=noopener]), a[target=_blank]:not([rel~=noreferrer]):not([rel~=sponsored][referrerpolicy=strict-origin])').count()
            assert not any(address in p.content().replace('&amp;', '&') for address in held)
            assert not p.locator('script:not([src]):not([type="application/ld+json"])').count()
            canonical=p.locator('link[rel=canonical]').get_attribute('href')
            assert canonical not in canonicals
            canonicals.add(canonical)
            assert p.locator('meta[property="og:url"]').get_attribute('content')==canonical
            assert p.locator('meta[name=robots][content*=noindex]').count()==int('/preferiti/' in url)
            if '/preferiti/' not in url:
                assert canonical in sitemap
            json.loads(p.locator('script[type="application/ld+json"]').text_content())
            for href,rel in p.evaluate("""Array.from(document.querySelectorAll('a,link,img,source,script[src]'),a=>[a.href||a.src||new URL(a.srcset,location.href).href,a.rel])"""):
                if href.startswith(base):
                    local=root/urlparse(href).path.lstrip('/')
                    assert (local/'index.html' if local.is_dir() else local).is_file(),(url,href)
                elif href!=canonical and not href.startswith('mailto:'):
                    assert href in links and 'sponsored' in rel
                    seen.add(href)
            p.evaluate("Promise.all(Array.from(document.images, i=>{i.loading='eager';return i.decode()}))")
            assert not p.locator('img:not([alt])').count()
            assert 'In qualità di Affiliato Amazon io ricevo un guadagno dagli acquisti idonei.' in p.inner_text('footer')
            assert p.locator('.paid-notice + a[rel~=sponsored]').count()==p.locator('a[rel~=sponsored]').count()
            assert p.locator('.paid-notice').count()==p.locator('a[rel~=sponsored]').count()
            for size in sizes:
                p.set_viewport_size(dict(width=size,height=844))
                assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'), (url,size)
                assert p.evaluate('''Array.from(document.querySelectorAll('a[rel~=sponsored]')).every(a=>{
                    if(!a.getClientRects().length) return true;
                    const label=a.previousElementSibling;
                    const gap=a.getBoundingClientRect().top-label.getBoundingClientRect().bottom;
                    return label.innerText.includes('Pubblicità') && label.checkVisibility({opacityProperty:true,visibilityProperty:true})
                        && gap>=0 && gap<=8;
                })'''), (url,size)
            if os.getenv('AXE'):
                p.evaluate('() => { ' + Path(os.environ['AXE']).read_text() + '\n}')
                problems=p.evaluate("""async()=> (await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa']}})).violations.map(v=>[v.id,v.nodes[0].target])""")
                if problems: errors.append((url,problems))
        assert seen==links
        assert sitemap=={c for c in canonicals if not c.endswith('/preferiti/')}
        print(len(pages),'pages,',len(pages)*len(sizes),'layouts,',len(links),'URLs')
        p.set_viewport_size(dict(width=390,height=844))
        p.goto(base)
        assert p.evaluate("async()=> (await fetch('robots.txt')).ok")
        p.fill('input','<b>prova</b>')
        assert p.is_visible('#empty') and p.locator('.grid b').count()==0
        p.fill('input','')
        for item in data:
            p.fill('input',item['asin'] or item['title'])
            card = p.locator('.card:visible')
            assert card.count()==1 and card.get_attribute('data-id')==item['id']
            dest=card.locator('a.cta').get_attribute('href')
            if item.get('review_guide'):
                assert dest == './prodotti/'+item['id']+'/'
            else:
                assert dest == item['url']
        p.fill('input','')
        assert p.locator('.cta').first.bounding_box()['y']+46<844
        for i,n in enumerate([8,3,5,5,5,5,5]):
            p.locator('[data-filter]').nth(i).click()
            assert p.locator('.card:visible').count()==n
        p.locator('[data-filter]').first.click()
        p.fill('input','LISEN')
        assert p.inner_text('#count')=='1 prodotto'
        p.fill('input','xjzz')
        p.click('#empty a')
        for expected in (16,24,28):
            p.click('#more')
            assert p.locator('.card:visible').count()==expected
        assert p.is_hidden('#more')
        for btn in p.locator('.zoom').all():
            btn.tap()
            img=p.locator('dialog > img')
            assert img.get_attribute('src').endswith(btn.locator('img').get_attribute('src').split('/')[-1])
            assert p.locator('.thumbs button').count()==28
            original=img.get_attribute('src')
            p.keyboard.press('ArrowRight')
            assert img.get_attribute('src')!=original
            p.evaluate('''()=>{
              const el=document.querySelector('dialog');
              for(const [type,x] of [['touchstart',10],['touchend',190]]){
                const t=new Touch({identifier:1,target:el,clientX:x});
                el.dispatchEvent(new TouchEvent(type,{touches:[t],changedTouches:[t]}));
              }
            }''')
            assert img.get_attribute('src')==original
            p.locator('.thumbs button').last.click()
            assert p.locator('.thumbs [aria-current=true]').get_attribute('aria-label')==img.get_attribute('alt')
            p.keyboard.press('Escape')
            assert not p.is_visible('dialog')
        p.locator('.save').first.tap()
        p.goto(base+'preferiti/')
        assert p.locator('.card:visible').count()==1
        p.locator('.save:visible').tap()
        assert p.is_visible('#empty')
        p.fill('input','mohard')
        p.press('input','Enter')
        p.wait_for_url('**/?q=mohard')
        assert p.inner_text('#count')=='1 prodotto'
        nojs=browser.new_page(java_script_enabled=False)
        nojs.goto(base)
        assert nojs.locator('.cta:visible').count()==28
        nojs.locator('[data-filter=Comfort]').click()
        assert nojs.locator('.cta').count()==5
        assert not errors,errors[:5]
        print('Search, filters, pagination, galleries, favorites, no-JS and requests OK')
        browser.close()
    server.shutdown()

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as temp:
        with zipfile.ZipFile('preview.zip') as z:
            z.extractall(temp)
        check_site(Path(temp))
