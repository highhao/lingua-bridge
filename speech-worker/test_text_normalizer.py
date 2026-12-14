import unittest
from text_normalizer import traditional_text


class TraditionalTextTest(unittest.TestCase):
    def test_simplified_chinese_and_mixed_english(self):
        self.assertEqual(traditional_text('你好很高兴认识你 Hello'), '你好很高興認識你 Hello')
