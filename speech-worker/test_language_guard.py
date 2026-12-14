import unittest
from language_guard import supported_input
from stream_pipeline import Language


class ScriptGuardTest(unittest.TestCase):
    def test_match_and_mismatch(self):
        self.assertTrue(supported_input('HOW ARE YOU', Language.EN))
        self.assertTrue(supported_input('你好嗎', Language.ZH_TW))
        self.assertFalse(supported_input('你好', Language.EN))
        self.assertFalse(supported_input('HELLO', Language.ZH_TW))

    def test_mixed_and_digits_are_not_assumed(self):
        for text in ('我是 Q', '你好 hello', '123'):
            for language in (Language.EN, Language.ZH_TW):
                self.assertFalse(supported_input(text, language))
