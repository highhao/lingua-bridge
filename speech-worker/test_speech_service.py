import base64
import io
import unittest
import wave
from unittest.mock import patch
import process_audio  # Set local-only model data paths before loading Argos.

from speech_service import ArgosTranslator, PcmDecoder, SpeechService, WhisperRecognizer
from language_config import SUPPORTED_PAIRS


def sample(rate=16000, seconds=1):
    data = io.BytesIO()
    with wave.open(data, 'wb') as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes(bytes(rate * seconds * 2))
    return base64.b64encode(data.getvalue()).decode('ascii')


class FakeRecognizer:
    def recognize(self, samples):
        return '你好'


class FakeTranslator:
    def translate(self, text):
        return 'Hello'


class SpeechServiceTest(unittest.TestCase):
    def test_valid_audio_is_translated_by_injected_services(self):
        result = SpeechService(PcmDecoder(), FakeRecognizer(), FakeTranslator()).process(sample())
        self.assertEqual((result.source_text, result.translated_text), ('你好', 'Hello'))

    def test_invalid_audio_format_is_rejected(self):
        with self.assertRaises(ValueError):
            PcmDecoder().decode(sample(rate=8000))

    def test_oversized_audio_is_rejected(self):
        with self.assertRaises(ValueError):
            PcmDecoder().decode(sample(seconds=11))

    def test_language_codes_pass_to_translation_adapter(self):
        with patch('argostranslate.translate.translate', return_value='hello') as translate:
            self.assertEqual(ArgosTranslator(SUPPORTED_PAIRS[('zh-TW', 'en')]).translate('你好'), 'hello')
            translate.assert_called_once_with('你好', 'zh', 'en')

    def test_speech_recognizer_uses_chinese_model_code(self):
        with patch('faster_whisper.WhisperModel') as model:
            model.return_value.transcribe.return_value = ([], None)
            recognizer = WhisperRecognizer(process_audio.root / 'models' / 'whisper', SUPPORTED_PAIRS[('zh-TW', 'en')])
            recognizer.recognize(PcmDecoder().decode(sample()))
            self.assertEqual(model.return_value.transcribe.call_args.kwargs['language'], 'zh')


if __name__ == '__main__':
    unittest.main()
