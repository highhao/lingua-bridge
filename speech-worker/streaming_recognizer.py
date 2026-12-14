"""Streaming ASR adapter. This module does not open devices or network ports."""
from dataclasses import dataclass
from pathlib import Path
import numpy as np


@dataclass(frozen=True)
class RecognitionUpdate:
    text: str
    final: bool


class StreamingRecognizer:
    def __init__(self, model_dir: Path, threads: int = 2, trailing_silence: float = 1.8):
        if not 0.5 <= trailing_silence <= 5.0:
            raise ValueError('trailing silence must be between 0.5 and 5 seconds')
        import sherpa_onnx
        self._recognizer = sherpa_onnx.OnlineRecognizer.from_transducer(
            tokens=str(model_dir / 'tokens.txt'),
            encoder=str(model_dir / 'encoder-epoch-99-avg-1.int8.onnx'),
            decoder=str(model_dir / 'decoder-epoch-99-avg-1.onnx'),
            joiner=str(model_dir / 'joiner-epoch-99-avg-1.int8.onnx'),
            num_threads=threads, sample_rate=16000, enable_endpoint_detection=True,
            rule2_min_trailing_silence=trailing_silence,
        )

    def new_stream(self):
        return self._recognizer.create_stream()

    def accept(self, stream, pcm: np.ndarray) -> RecognitionUpdate:
        if pcm.dtype != np.float32 or pcm.ndim != 1 or len(pcm) > 16000:
            raise ValueError('Expected at most one second of mono float32 PCM')
        stream.accept_waveform(16000, pcm)
        while self._recognizer.is_ready(stream):
            self._recognizer.decode_stream(stream)
        text = self._recognizer.get_result(stream)
        final = self._recognizer.is_endpoint(stream)
        if final:
            self._recognizer.reset(stream)
        return RecognitionUpdate(text, final)

    def finish(self, stream) -> RecognitionUpdate:
        """Flush the recognizer at end of input; not used for continuous endpointing."""
        stream.input_finished()
        while self._recognizer.is_ready(stream):
            self._recognizer.decode_stream(stream)
        return RecognitionUpdate(self._recognizer.get_result(stream), True)
