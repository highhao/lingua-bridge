import unittest
from types import SimpleNamespace
from gemini_session import caption_event


class CaptionTest(unittest.TestCase):
    def test_traditional_chinese_on_chinese_side_only(self):
        data = SimpleNamespace(text='语音', finished=False)
        self.assertEqual(caption_event('TRANSLATED', data, 'zh-TW')['text'], '語音')
        self.assertEqual(caption_event('ORIGINAL', data, 'en')['text'], '語音')
        self.assertEqual(caption_event('ORIGINAL', data, 'zh-TW')['text'], '语音')

    def test_empty_final_signal_is_preserved(self):
        data = SimpleNamespace(text=None, finished=True)
        result = caption_event('ORIGINAL', data, 'zh-TW')
        self.assertEqual(result, {'type': 'ORIGINAL', 'text': '', 'finished': True})
