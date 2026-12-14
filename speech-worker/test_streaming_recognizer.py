import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch
from streaming_recognizer import StreamingRecognizer


class EndpointConfigurationTest(unittest.TestCase):
    def test_endpoint_default_uses_pause_tolerance(self):
        with patch('sherpa_onnx.OnlineRecognizer.from_transducer', return_value=MagicMock()) as factory:
            StreamingRecognizer(Path('unused'))
            self.assertEqual(factory.call_args.kwargs['rule2_min_trailing_silence'], 1.8)
            self.assertTrue(factory.call_args.kwargs['enable_endpoint_detection'])

    def test_invalid_pause_tolerance_is_rejected(self):
        with self.assertRaises(ValueError):
            StreamingRecognizer(Path('unused'), trailing_silence=0)
