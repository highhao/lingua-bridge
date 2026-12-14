import unittest
from unittest.mock import patch

import numpy as np

import gemini_live


class GeminiAudioTest(unittest.TestCase):
    def test_float_audio_is_converted_to_pcm16(self):
        source = np.array([-1.0, 0.0, 1.0], dtype='<f4').tobytes()
        self.assertEqual(np.frombuffer(gemini_live.pcm16(source), dtype='<i2').tolist(), [-32767, 0, 32767])

    def test_invalid_audio_is_rejected(self):
        for source in (b'', b'123', np.array([float('nan')], dtype='<f4').tobytes(), b'0' * 10244):
            with self.subTest(source=source[:8]), self.assertRaises(ValueError):
                gemini_live.pcm16(source)

    def test_environment_key_takes_precedence(self):
        with patch.dict('os.environ', {'GEMINI_API_KEY': 'test-only'}):
            self.assertEqual(gemini_live.api_key(), 'test-only')

    def test_both_directions_use_the_same_fixed_voice(self):
        for target in ('en', 'zh-TW'):
            with self.subTest(target=target), patch('google.genai.Client') as client:
                gemini_live.connect('test-only', target)
                arguments = client.return_value.aio.live.connect.call_args.kwargs
                config = arguments['config']
                self.assertEqual(arguments['model'], gemini_live.MODEL)
                self.assertEqual(config.translation_config.target_language_code, target)
                self.assertFalse(config.translation_config.echo_target_language)
                voice = config.speech_config.voice_config.prebuilt_voice_config
                self.assertEqual(voice.voice_name, 'Puck')
                self.assertEqual(config.system_instruction, gemini_live.TRANSLATION_CONTEXT[target])
                self.assertIsNotNone(config.input_audio_transcription)
                self.assertIsNotNone(config.output_audio_transcription)


if __name__ == '__main__':
    unittest.main()
