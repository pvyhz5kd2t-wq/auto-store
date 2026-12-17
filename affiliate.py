"""Local validation only. An ASIN-shaped string does not prove a listing exists."""
import re
from urllib.parse import parse_qs, urlsplit

TRACKING_ID = 'autostoreital-21'
SHORT = {
    'supporto-lisen': 'https://link.amazon/B095SMPBw',
    'supporto-mohard': 'https://link.amazon/B02RqcWYM',
}

# Allow only parameters observed on direct and SiteStripe product URLs.
PARAMS = set('''tag linkCode linkId __mk_it_IT crid dib dib_tag keywords qid sprefix
sr th gaOptInStatus ref_ pd_rd_plhdr hsa_cr_id i aref _encoding pf_rd_p pf_rd_r
pd_rd_wg pd_rd_w content-id pd_rd_r s'''.split())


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
            if key not in SHORT or url != SHORT[key]:
                raise ValueError(f'Link senza ASIN documentato: {key}')
            continue
        affiliate_url(asin)
        if asin in seen_asins:
            raise ValueError(f'ASIN duplicato: {asin}')
        seen_asins.add(asin)
        parts = urlsplit(url or '')
        path = rf'/(?:[a-zA-Z0-9%._~-]+/dp|dp|gp/aw/d)/{asin}'
        if (parts.scheme != 'https' or parts.netloc != 'www.amazon.it'
                or not re.fullmatch(path, parts.path)
                or re.search(r'[\s#<>"]|%(?![0-9A-Fa-f]{2})', url)):
            raise ValueError(f'Controlla destinazione e ASIN: {key}')
        params = parse_qs(parts.query, keep_blank_values=True, strict_parsing=True)
        if (params.get('tag') != [TRACKING_ID] or set(params) - PARAMS
                or any(len(v) != 1 or not v[0] for v in params.values())):
            raise ValueError(f'Parametri non validi: {key}')
