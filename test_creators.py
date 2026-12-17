import os
import unittest
from unittest.mock import patch

import creators
from affiliate import affiliate_url

# Owner-supplied URL used only as a protocol fixture.
ASIN = 'B0096ND5YU'
URL = affiliate_url(ASIN)
ITEM = {'asin': ASIN, 'detailPageURL': URL, 'itemInfo': {'title': {'displayValue': 'Fixture'}}}


class CreatorTests(unittest.TestCase):
    @patch.dict(os.environ, {}, clear=True)
    @patch('creators.post')
    def test_missing_credentials(self, post):
        with self.assertRaises(RuntimeError):
            creators.lookup({'asin': ASIN})
        post.assert_not_called()

    @patch('creators.get_token', return_value='mock')
    @patch('creators.post')
    def test_search_and_lookup(self, post, token):
        for record, field, operation in [
                ({'asin': ASIN}, 'itemsResult', 'getItems'),
                ({'name': 'Fixture'}, 'searchResult', 'searchItems')]:
            post.return_value = {field: {'items': [ITEM]}}
            self.assertEqual(creators.lookup(record), [(ASIN, 'Fixture', URL)])
            endpoint, body, headers = post.call_args.args
            self.assertEqual(endpoint, creators.API + operation)
            self.assertEqual(headers['x-marketplace'], 'www.amazon.it')
            self.assertEqual(body['partnerTag'], 'autostoreital-21')

    @patch('creators.get_token', return_value='mock')
    @patch('creators.post')
    def test_reject_inconsistent_results(self, post, token):
        post.return_value = {'itemsResult': {'items': [
            dict(ITEM,detailPageURL=url) for url in
            (URL+'x', URL.replace('.it/', '.com/'), URL.replace(ASIN, ''), URL+'&tag=')]}}
        self.assertEqual(creators.lookup({'asin': ASIN}), [])
