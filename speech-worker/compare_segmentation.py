"""Deterministic test replay: same approved WAV joined with silence gaps."""
import json
from pathlib import Path
import time
import wave
import numpy as np
from streaming_recognizer import StreamingRecognizer

root = Path(__file__).resolve().parents[1]
with wave.open(str(root / 'sample-english.wav'), 'rb') as wav:
    if (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) != (1, 2, 16000):
        raise ValueError('Invalid fixture format')
    samples = np.frombuffer(wav.readframes(wav.getnframes()), dtype='<i2').astype(np.float32) / 32768

def replay(recognizer, gap_seconds):
    stream = recognizer.new_stream()
    gap = np.zeros(round(16000 * gap_seconds), dtype=np.float32)
    audio = np.concatenate((samples, gap, samples, np.zeros(48000, dtype=np.float32)))
    final_offsets = []
    for i in range(0, len(audio), 2560):
        update = recognizer.accept(stream, audio[i:i+2560])
        if update.final and update.text:
            final_offsets.append(round(min(i + 2560, len(audio)) / 16000, 2))
    return final_offsets

results = {}
for threshold in (1.2, 1.8):
    start = time.perf_counter()
    model = StreamingRecognizer(root / 'models' / 'sherpa-zh-en-small', trailing_silence=threshold)
    results[str(threshold)] = {'load_ms': round((time.perf_counter()-start)*1000),
                               'short_gap_0_6s': replay(model, .6),
                               'long_gap_2_4s': replay(model, 2.4)}
print(json.dumps(results))
