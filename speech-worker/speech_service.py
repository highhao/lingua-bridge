"""Speech processing responsibilities for the local short-audio prototype."""
import base64
import io
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

import numpy as np
from language_config import LanguagePair
from text_normalizer import traditional_text


@dataclass(frozen=True)
class SpeechResult:
    source_text: str
    translated_text: str


class Recognizer(Protocol):
    def recognize(self, samples: np.ndarray) -> str: ...


class Translator(Protocol):
    def translate(self, text: str) -> str: ...


class PcmDecoder:
    def decode(self, encoded: str) -> np.ndarray:
        audio = base64.b64decode(encoded, validate=True)
        if len(audio) > 350_000:
            raise ValueError("audio exceeds size limit")
        with wave.open(io.BytesIO(audio), "rb") as wav:
            if (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) != (1, 2, 16000):
                raise ValueError("expected 16kHz mono 16-bit PCM WAV")
            if not 0 < wav.getnframes() <= 16000 * 10:
                raise ValueError("invalid duration")
            return np.frombuffer(wav.readframes(wav.getnframes()), dtype="<i2").astype(np.float32) / 32768.0


class WhisperRecognizer:
    def __init__(self, model_path: Path, pair: LanguagePair):
        from faster_whisper import WhisperModel
        self._language = pair.recognition_code
        self._model = WhisperModel(str(model_path), device="cpu", compute_type="int8", local_files_only=True)

    def recognize(self, samples: np.ndarray) -> str:
        parts, _ = self._model.transcribe(samples, language=self._language, beam_size=1, vad_filter=True)
        text = "".join(part.text for part in parts).strip()
        return traditional_text(text) if self._language == 'zh' else text


class ArgosTranslator:
    def __init__(self, pair: LanguagePair):
        self._source = pair.translation_source_code
        self._target = pair.translation_target_code
        self._traditional = pair.target_code == "zh-TW"

    def translate(self, text: str) -> str:
        import argostranslate.translate
        result = argostranslate.translate.translate(text, self._source, self._target).strip()
        if self._traditional:
            from opencc import OpenCC
            result = OpenCC('s2twp').convert(result)
        return result


class SpeechService:
    def __init__(self, decoder: PcmDecoder, recognizer: Recognizer, translator: Translator):
        self._decoder = decoder
        self._recognizer = recognizer
        self._translator = translator

    def process(self, encoded_audio: str) -> SpeechResult:
        source = self._recognizer.recognize(self._decoder.decode(encoded_audio))
        if not source:
            raise ValueError("no speech detected")
        translated = self._translator.translate(source)
        if not translated:
            raise ValueError("empty translation")
        return SpeechResult(source, translated)
