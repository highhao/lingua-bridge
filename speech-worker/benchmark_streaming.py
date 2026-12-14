"""Replay WAV at 160 ms intervals and report model timing, not conversation content."""
import argparse
import json
from pathlib import Path
import time
import wave
import numpy as np
from streaming_recognizer import StreamingRecognizer

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('wav', type=Path)
parser.add_argument('--show-text', action='store_true', help='Print recognized text only for explicitly approved test samples')
args = parser.parse_args()
with wave.open(str(args.wav), 'rb') as wav:
    if (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) != (1, 2, 16000):
        raise ValueError('Expected 16 kHz, 16-bit mono WAV')
    samples = np.frombuffer(wav.readframes(wav.getnframes()), dtype='<i2').astype(np.float32) / 32768

start = time.perf_counter()
recognizer = StreamingRecognizer(root / 'models' / 'sherpa-zh-en-small')
load_ms = round((time.perf_counter() - start) * 1000)
stream = recognizer.new_stream()
start = time.perf_counter()
first_audio_ms = None
updates = 0
last = ''
final_texts = []
for offset in range(0, len(samples), 2560):
    result = recognizer.accept(stream, samples[offset:offset + 2560])
    if result.text and result.text != last:
        updates += 1
        if first_audio_ms is None:
            first_audio_ms = round(min(offset + 2560, len(samples)) / 16)
    last = '' if result.final else result.text
    if result.final and result.text:
        final_texts.append(result.text)
for _ in range(5):
    result = recognizer.accept(stream, np.zeros(2560, dtype=np.float32))
    if result.text:
        last = result.text
    if result.final:
        if result.text:
            final_texts.append(result.text)
        last = ''
result = recognizer.finish(stream)
if result.text:
    last = result.text
elapsed = time.perf_counter() - start
report = {'audio_ms': round(len(samples) / 16), 'model_load_ms': load_ms,
                  'processing_ms': round(elapsed * 1000), 'first_partial_audio_offset_ms': first_audio_ms,
                  'partial_updates': updates, 'rtf': round(elapsed / (len(samples) / 16000), 3)}
if args.show_text:
    report['test_text'] = ' '.join(final_texts + ([last] if last else []))
print(json.dumps(report))
