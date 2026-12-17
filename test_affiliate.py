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
        self.assertEqual(sum(bool(p['asin']) for p in items), 26)
        self.assertTrue(all(p['url'] for p in items))

    def test_sitestripe_desktop_and_mobile(self):
        for item in items[16:]:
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

    def test_no_guessing(self):
        for link in [p for p in items if not p['asin'] and p['url']]:
            with self.assertRaises(ValueError):
                affiliate_url(link['url'].split('/')[-1])
            with self.assertRaises(ValueError):
                validate([dict(link,id='wrong-product')])
        with self.assertRaises(ValueError):
            validate([dict(direct,asin=None)])
