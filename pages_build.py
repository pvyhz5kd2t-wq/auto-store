"""Generate only static Cloudflare Pages files. Never deploy."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile

root = Path(__file__).resolve().parent
origin = os.getenv('SITE_URL', '').rstrip('/')
if not re.fullmatch(r'https://[a-z0-9-]+(?:\.[a-z0-9-]+)+', origin):
    sys.exit('Set SITE_URL to the final HTTPS origin without a path.')
if os.getenv('CF_PAGES') and (origin.endswith('.invalid') or
        not re.fullmatch(r'[a-f0-9]{40}', os.getenv('APPROVED_COMMIT', '')) or
        os.getenv('CF_PAGES_BRANCH') != 'release-pages' or
        os.getenv('APPROVED_COMMIT') != os.getenv('CF_PAGES_COMMIT_SHA', '')):
    sys.exit('Production requires release-pages and an approved commit SHA.')
env = dict(os.environ, SITE_URL=origin, PAGES_BUILD='1',
           HOST_PRIVACY=os.getenv('CF_HOST_PRIVACY') or
           'Cloudflare Pages tratta dati tecnici per la distribuzione delle pagine e la sicurezza della rete. La durata dei log dipende dalle finalità di sicurezza e dalle impostazioni del servizio. Per informazioni sui trattamenti del fornitore consulta la Privacy Policy di Cloudflare.')
with tempfile.TemporaryDirectory(dir=root) as folder:
    tmp = Path(folder)
    for name in ('assets', 'source'):
        shutil.copytree(root/name, tmp/name)
    subprocess.run([sys.executable, root/'build.py'], cwd=tmp, env=env, check=True)
    out = tmp/'dist'
    with ZipFile(tmp/'preview.zip') as z:
        z.extractall(out)
    if len(list(out.rglob('index.html'))) != 55 or 'GitHub' in (out/'privacy/index.html').read_text():
        sys.exit('Check routes and hosting disclosure.')
    (out/'404.html').write_text('<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Pagina non trovata | AUTO STORE Italia</title><h1>Pagina non trovata</h1><a href="/">Torna al catalogo</a></html>')
    csp = re.search('http-equiv="Content-Security-Policy" content="([^"]+)"', (out/'index.html').read_text())[1]
    (out/'_headers').write_text(f"""/*
  Content-Security-Policy: {csp}; frame-ancestors 'none'
  X-Frame-Options: DENY
  X-Content-Type-Options: nosniff
  Referrer-Policy: no-referrer
  Permissions-Policy: camera=(), microphone=(), geolocation=()
/assets/*
  Cache-Control: public, max-age=3600, must-revalidate
""")
    target = root/'dist'
    if target.exists():
        if not (target/'_headers').is_file() or not (target/'sitemap.xml').is_file():
            sys.exit('Unexpected dist directory.')
        target.rename(tmp/'previous')
    out.rename(target)
