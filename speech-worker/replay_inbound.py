"""Local real-time-paced English-to-Traditional-Chinese smoke test; no network or device."""
import argparse
import asyncio
import json
import sys
import time
import wave
from pathlib import Path

root = Path(__file__).resolve().parents[1]
# Reuse the current worker's Argos environment while evaluating the separately installed ASR.
sys.path.append(str(root / '.venv-stream' / 'Lib' / 'site-packages'))
import numpy as np
import process_audio  # sets local-only Argos resource locations before importing translator
from language_config import SUPPORTED_PAIRS
from speech_service import ArgosTranslator
from stream_pipeline import Direction, EventType, Language, StreamPipeline
from streaming_recognizer import StreamingRecognizer


async def run(path: Path, show_text: bool):
    with wave.open(str(path), 'rb') as wav:
        if (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) != (1, 2, 16000):
            raise ValueError('Expected 16kHz mono 16-bit PCM WAV')
        if wav.getnframes() > 16000 * 600:
            raise ValueError('Replay limited to ten minutes')
        samples = np.frombuffer(wav.readframes(wav.getnframes()), dtype='<i2').astype(np.float32) / 32768
    if not len(samples):
        raise ValueError('Empty audio')
    start = time.perf_counter()
    recognizer = StreamingRecognizer(root / 'models' / 'sherpa-zh-en-small')
    translator = ArgosTranslator(SUPPORTED_PAIRS[('en', 'zh-TW')])
    # Warm Argos before playback, separately reported as model readiness cost.
    await asyncio.to_thread(translator.translate, 'Hello')
    warmup_ms = round((time.perf_counter() - start) * 1000)
    stream = recognizer.new_stream()
    events = []
    start = time.perf_counter()
    worst_lag_ms = 0

    def emit(event):
        entry = {'type': event.type.value, 'utterance_id': event.utterance_id,
                 'revision': event.revision, 'elapsed_ms': round((time.perf_counter() - start) * 1000)}
        if show_text:
            entry['text'] = event.text
        events.append(entry)

    pipeline = StreamPipeline(Direction.INBOUND, lambda text, language: translator.translate(text), emit)
    pipeline.start()
    try:
        for offset in range(0, len(samples), 2560):
            chunk = samples[offset:offset + 2560]
            # Schedule against a single monotonic clock to avoid cumulative sleep drift.
            deadline = start + (offset + len(chunk)) / 16000
            await asyncio.sleep(max(0, deadline - time.perf_counter()))
            worst_lag_ms = max(worst_lag_ms, round((time.perf_counter() - deadline) * 1000))
            update = recognizer.accept(stream, chunk)
            pipeline.accept(update.text, update.final, Language.EN)
        # Deliberate 1.5s simulated silence to let endpoint detection finish the last phrase.
        for index in range(10):
            deadline = start + len(samples) / 16000 + (index + 1) * .16
            await asyncio.sleep(max(0, deadline - time.perf_counter()))
            worst_lag_ms = max(worst_lag_ms, round((time.perf_counter() - deadline) * 1000))
            update = recognizer.accept(stream, np.zeros(2560, dtype=np.float32))
            pipeline.accept(update.text, update.final, Language.EN)
        update = recognizer.finish(stream)
        pipeline.accept(update.text, True, Language.EN)
        await pipeline.drain(30)
    finally:
        await pipeline.close()
    print(json.dumps({'mode': 'paced replay, fixed English source', 'audio_ms': round(len(samples) / 16),
                      'warmup_ms': warmup_ms, 'worst_pacing_lag_ms': worst_lag_ms, 'events': events}, ensure_ascii=True))
    if not any(e['type'] == EventType.TRANSLATED.value for e in events):
        raise RuntimeError('No translated result')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('wav', type=Path)
    parser.add_argument('--show-text', action='store_true', help='Print content only for approved test samples')
    args = parser.parse_args()
    asyncio.run(run(args.wav, args.show_text))
