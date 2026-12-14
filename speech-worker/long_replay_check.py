"""Offline three-minute ASR boundary check, not a real-time latency benchmark."""
import json
from pathlib import Path
from time import perf_counter
import wave
import numpy as np
from streaming_recognizer import StreamingRecognizer

root = Path(__file__).resolve().parents[1]
with wave.open(str(root / 'sample-english.wav'), 'rb') as wav:
    if (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) != (1, 2, 16000):
        raise ValueError('Unexpected WAV format')
    sample = np.frombuffer(wav.readframes(wav.getnframes()), dtype='<i2').astype(np.float32) / 32768
audio = np.tile(np.concatenate([sample, np.zeros(32000, dtype=np.float32)]), 18)
model = StreamingRecognizer(root / 'models' / 'sherpa-zh-en-small')
stream = model.new_stream()
segments = []
start = perf_counter()
for offset in range(0, len(audio), 2560):
    part = model.accept(stream, audio[offset:offset + 2560])
    if part.final and part.text:
        segments.append(part.text)
last = model.finish(stream)
if last.text:
    segments.append(last.text)
expected = 'AND SO MY FELLOW AMERICANS ASK NOT WHAT YOUR COUNTRY CAN DO FOR YOU'
print(json.dumps({'audio_seconds': len(audio)/16000, 'expected_repetitions': 18,
                  'final_segments': len(segments), 'exact_reference_matches': sum(x == expected for x in segments),
                  'processing_seconds': round(perf_counter()-start, 3),
                  'note': 'offline fast replay; not microphone, translation, or end-to-end latency'}))
