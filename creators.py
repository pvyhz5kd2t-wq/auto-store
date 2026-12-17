"""Interactive, read-only Amazon.it product lookup. No response files or automatic publishing."""
import argparse
import json
import os
from pathlib import Path
import re
from urllib.error import HTTPError, URLError
from urllib.request import build_opener, HTTPRedirectHandler, Request
from urllib.parse import urlsplit, parse_qs

from affiliate import TRACKING_ID, affiliate_url

TOKEN = 'https://api.amazon.co.uk/auth/o2/token'
API = 'https://creatorsapi.amazon/catalog/v1/'
MARKET = 'www.amazon.it'


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def post(url, payload, headers=None):
    request = Request(url, data=json.dumps(payload).encode(),
                      headers={'Content-Type': 'application/json', **(headers or {})})
    try:
        with build_opener(NoRedirect).open(request, timeout=20) as response:
            return json.load(response)
    except HTTPError as exc:
        raise RuntimeError(f'{urlsplit(url).hostname}: HTTP {exc.code}') from None
    except (URLError, OSError, ValueError):
        raise RuntimeError('Connessione o risposta API non valida') from None


def get_token():
    client = os.getenv('AMAZON_CREATORS_CLIENT_ID')
    secret = os.getenv('AMAZON_CREATORS_CLIENT_SECRET')
    if not client or not secret:
        raise RuntimeError('Mancano le credenziali Creators API EU 3.2')
    result = post(TOKEN, {'grant_type': 'client_credentials', 'client_id': client,
                          'client_secret': secret, 'scope': 'creatorsapi::default'})
    if not result.get('access_token'):
        raise RuntimeError('Token assente')
    return result['access_token']


def lookup(product):
    asin = product.get('asin')
    if asin:
        affiliate_url(asin)
        operation, field = 'getItems', 'itemsResult'
        params = {'itemIds': [asin], 'itemIdType': 'ASIN'}
    else:
        operation, field = 'searchItems', 'searchResult'
        params = {'keywords': product['name'], 'itemCount': 3}
    result = post(API + operation, {
        **params, 'partnerTag': TRACKING_ID, 'marketplace': MARKET,
        'resources': ['itemInfo.title']
    }, {'Authorization': 'Bearer ' + get_token(), 'x-marketplace': MARKET})
    if not isinstance(result.get(field), dict):
        raise RuntimeError('Risposta senza risultati utilizzabili. Controlla i permessi e la richiesta.')
    matches = []
    for item in result[field].get('items') or []:
        code = item.get('asin')
        link = urlsplit(item.get('detailPageURL') or '')
        title = ((item.get('itemInfo') or {}).get('title') or {}).get('displayValue')
        if (not title or (asin and code != asin) or link.scheme != 'https'
                or link.netloc != MARKET or not re.fullmatch('[A-Z0-9]{10}', code or '')
                or not re.search(r'/dp/'+code+r'(?:/|$)', link.path)
                or parse_qs(link.query, keep_blank_values=True).get('tag') != [TRACKING_ID]):
            continue
        matches.append((code, ' '.join(title.split()), item['detailPageURL']))
    return matches


if __name__ == '__main__':
    catalog = {p['id']: p for p in json.loads(Path('source/catalog.json').read_text())}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('id', choices=list(catalog))
    item = catalog[parser.parse_args().id]
    try:
        results = lookup(item)
    except RuntimeError as error:
        raise SystemExit(str(error))
    if not results:
        raise SystemExit('Nessun candidato con ASIN, destinazione e tag coerenti.')
    print('Verifica manualmente prodotto e variante. Nessuna modifica al catalogo.')
    for match in results:
        print(*match, sep='\n')
