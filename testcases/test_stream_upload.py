import unittest
from unittest.mock import patch

from requests.exceptions import InvalidSchema, MissingSchema

from wcs import Client
from wcs.commons.config import Config


class StreamUploadTest(unittest.TestCase):
    def setUp(self):
        cfg = Config()
        cfg.access_key = cfg.secret_key = 'test'
        cfg.put_url = 'https://upload.example.com'
        self.client = Client(cfg)

    @patch('requests.adapters.HTTPAdapter.send')
    def test_local_paths_suggest_simple_upload(self, send):
        for path, error in [('1.srt', MissingSchema), (r'C:\subs\1.srt', InvalidSchema)]:
            with self.subTest(path=path):
                with self.assertRaisesRegex(error, r'HTTP.*simple_upload') as raised:
                    self.client.stream_upload(path, 'bucket', '1.srt')
                self.assertNotIn('https://1.srt', str(raised.exception))
        send.assert_not_called()

    @patch('requests.get')
    def test_invalid_redirect_keeps_original_error(self, get):
        get.side_effect = InvalidSchema('unsupported redirect')
        with self.assertRaises(InvalidSchema) as raised:
            self.client.stream_upload('https://example.com/1.srt', 'bucket', '1.srt')
        self.assertIs(raised.exception, get.side_effect)

    @patch('requests.Session.post')
    @patch('requests.get')
    def test_upload_from_url(self, get, post):
        url = 'https://example.com/1.srt'
        get.return_value.content = b'subtitle data'
        post.return_value.status_code = 200
        result = self.client.stream_upload(url, 'bucket', '1.srt')
        get.assert_called_once_with(url)
        self.assertIn(b'subtitle data', post.call_args[1]['data'])
        self.assertEqual(result[0], 200)
