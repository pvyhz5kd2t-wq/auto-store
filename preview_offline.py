"""Create a private, single-file review copy of the HTML build, without a server."""
import base64
import json
import mimetypes
import re
from html import unescape
from pathlib import Path
from urllib.parse import urljoin
from zipfile import ZipFile


def render():
    pages, assets = {}, {}
    with ZipFile('preview.zip') as archive:
        for name in archive.namelist():
            if name.endswith('index.html'):
                html = archive.read(name).decode()
                route = '/' + name.removesuffix('index.html')
                body = html.split('<body id="top">')[1].split('</body>')[0]
                body = re.sub(r'(?:\.\./|\./)*assets/([\w.-]+)', r'@@\1@@', body)
                body = re.sub(r'href="(\.[^"]*)"', lambda m: 'href="#'+urljoin(route,m[1])+'"', body)
                pages[route] = [unescape(html.split('<title>')[1].split('</title>')[0]), body]
            elif name.endswith(('.svg','.webp')):
                assets[Path(name).name] = 'data:'+mimetypes.guess_type(name)[0]+';base64,'+base64.b64encode(archive.read(name)).decode()
        css = archive.read('assets/style.css').decode()
        app = archive.read('assets/app.js').decode()
    app = app.replace('location.search','query').replace('location.pathname','"#/"')
    app = app.replace("image.src.replace('.webp','-small.webp')",'image.src')
    template = r'''<!doctype html><html lang="it"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>AUTO STORE Italia</title><style>__CSS__</style><body id="top"><script>
const pages=__PAGES__, assets=__ASSETS__;
function openPage(){
 const [route, query=''] = location.hash.slice(1).split('?');
 const [title, body] = pages[route] || pages['/'];
 document.title=title;
 document.body.innerHTML=body.replace(/@@([\w.-]+)@@/g, (_,key)=>assets[key]);
 window.scrollTo(0,0);
 if (route && route!=='/') document.querySelector('form').onsubmit=e=>{
   e.preventDefault();
   location.hash='/?q='+encodeURIComponent(e.target.elements.q.value);
 };
 __APP__
}
document.addEventListener('click',e=>{
 const link=e.target.closest('a');
 const id=link?.getAttribute('href');
 if (!['#main','#top','#catalogo'].includes(id)) return;
 e.preventDefault();
 document.querySelector(id).scrollIntoView();
});
window.onhashchange=openPage;
openPage();
</script></body></html>'''
    return (template.replace('__CSS__',css).replace('__APP__',app)
            .replace('__PAGES__',json.dumps(pages).replace('</','<\\/'))
            .replace('__ASSETS__',json.dumps(assets)))


if __name__=='__main__':
    import sys
    Path(sys.argv[1]).write_text(render(),encoding='utf-8')
