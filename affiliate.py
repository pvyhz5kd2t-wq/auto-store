"""Local validation only. An ASIN-shaped string does not prove a listing exists."""
import re
from urllib.parse import parse_qs, urlsplit, urlencode

TRACKING_ID = 'autostoreital-21'
SHORT = {
    'supporto-lisen': 'https://link.amazon/B095SMPBw',
    'supporto-mohard': 'https://link.amazon/B02RqcWYM',
}

def affiliate_url(asin):
    if not isinstance(asin, str) or not re.fullmatch(r'[A-Z0-9]{10}', asin):
        raise ValueError('ASIN non valido')
    return f'https://www.amazon.it/dp/{asin}?tag={TRACKING_ID}'

def validate(items):
    seen_ids, seen_asins = set(), set()
    for item in items:
        key, asin, url = item['id'], item['asin'], item['url']
        if not re.fullmatch('[a-z0-9-]+', key) or key in seen_ids:
            raise ValueError(f'ID non valido o duplicato: {key}')
        seen_ids.add(key)
        if asin is None:
            if url != SHORT.get(key):
                raise ValueError(f'Link senza ASIN documentato: {key}')
            continue
        canonical = affiliate_url(asin)
        if asin in seen_asins:
            raise ValueError(f'ASIN duplicato: {asin}')
        seen_asins.add(asin)
        if not url or not url.startswith(canonical):
            raise ValueError(f'Controlla destinazione e tag: {key}')
        parts = urlsplit(url)
        params = parse_qs(parts.query, keep_blank_values=True, strict_parsing=True)
        if (parts.fragment or parts.query != urlencode(params, doseq=True)
                or params.get('tag') != [TRACKING_ID]
                or set(params) - {'tag', 'linkCode', 'linkId'}
                or any(len(values)!=1 or not re.fullmatch('[A-Za-z0-9_-]+',values[0])
                       for values in params.values())):
            raise ValueError(f'Parametri non validi: {key}')
