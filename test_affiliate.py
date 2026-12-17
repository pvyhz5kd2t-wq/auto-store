import json
from pathlib import Path
import unittest
from urllib.parse import urlsplit, parse_qs
from affiliate import affiliate_url, validate

items = json.loads(Path('source/catalog.json').read_text())
direct = next(p for p in items if p['asin'])

class AffiliateTests(unittest.TestCase):
    def test_owner_example(self):
        self.assertEqual(affiliate_url('B0096ND5YU'),
                         'https://www.amazon.it/dp/B0096ND5YU?tag=autostoreital-21')

    def test_catalog(self):
        validate(items)
        self.assertEqual(len(items),28)
        for item in items:
            if item['asin']:
                link = urlsplit(item['url'])
                self.assertEqual(link.path.split('/')[-1], item['asin'])
                self.assertEqual(parse_qs(link.query)['tag'], ['autostoreital-21'])
        self.assertEqual(sum(bool(p['asin']) for p in items), 28)
        self.assertTrue(all(p['url'] for p in items))

    def test_sitestripe_desktop_and_mobile(self):
        for item in items[16:17] + items[18:]:
            with self.subTest(key=item['id']):
                self.assertIn('linkId=', item['url'])
                for edit in [item['url'].replace(item['asin'],''),
                             item['url'].replace('autostoreital-21','wrong'),
                             item['url']+'&tag=autostoreital-21']:
                    with self.assertRaises(ValueError):
                        validate([dict(item,url=edit)])

    def test_wrong_tag_or_destination(self):
        for url in [direct['url']+'&tag=',direct['url']+'x',direct['url'].replace('.it','.com'),
                    direct['url']+'#extra',direct['url'].split('?')[0],direct['url']+'&redirect=1']:
            with self.subTest(url=url), self.assertRaises(ValueError):
                validate([dict(direct,url=url)])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            validate([direct,dict(direct,id='duplicate')])

    def test_replacements_are_held(self):
        expected = {'portabicchieri-aggiuntivo': 'B0B77H2GFC',
                    'supporto-lisen': 'B0CGHNQ53C', 'supporto-mohard': 'B0GT8WXCWH'}
        self.assertEqual({p['id']:p['asin'] for p in items if p.get('review_guide')}, expected)
        for p in items:
            if p['id'] in expected:
                self.assertEqual(p['url'], affiliate_url(expected[p['id']]))
                self.assertFalse(p['photos'])

    def test_no_guessing(self):
        with self.assertRaises(ValueError):
            validate([dict(direct,asin=None)])
        with self.assertRaises(ValueError):
            validate([dict(direct,url='https://link.amazon/')])
