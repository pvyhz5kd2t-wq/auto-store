import json
from pathlib import Path
import unittest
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
                self.assertEqual(affiliate_url(item['asin']),item['url'].split('&')[0])

    def test_wrong_tag_or_destination(self):
        for url in [direct['url']+'&tag=',direct['url']+'x',direct['url'].replace('.it','.com'),
                    direct['url']+'#extra',direct['url'].split('?')[0],direct['url']+'&redirect=1']:
            with self.subTest(url=url), self.assertRaises(ValueError):
                validate([dict(direct,url=url)])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            validate([direct,dict(direct,id='duplicate')])

    def test_no_guessing(self):
        for link in [p for p in items if not p['asin'] and p['url']]:
            with self.assertRaises(ValueError):
                affiliate_url(link['url'].split('/')[-1])
            with self.assertRaises(ValueError):
                validate([dict(link,id='wrong-product')])
        with self.assertRaises(ValueError):
            validate([dict(direct,asin=None)])
