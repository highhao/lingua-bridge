"""Local diagnostic: report timings only; does not record audio or text."""
import base64
import importlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

root = Path(__file__).resolve().parents[1]
mvp = root.parent / 'mvp'
os.environ['XDG_DATA_HOME'] = str(mvp / 'data')
os.environ['XDG_CACHE_HOME'] = str(mvp / 'cache')
os.environ['XDG_CONFIG_HOME'] = str(mvp / 'config')
os.environ['ARGOS_CHUNK_TYPE'] = 'MINISBD'
clock = time.perf_counter

if len(sys.argv) > 1 and sys.argv[1] == '--child':
    t = clock()
    from language_config import SUPPORTED_PAIRS
    from speech_service import ArgosTranslator, PcmDecoder, WhisperRecognizer
    imports = clock() - t
    chinese = len(sys.argv) > 2 and sys.argv[2] == 'zh'
    pair = SUPPORTED_PAIRS[('zh-TW', 'en') if chinese else ('en', 'zh-TW')]
    t = clock()
    recognizer = WhisperRecognizer(mvp / 'models' / 'whisper', pair)
    model = clock() - t
    data = base64.b64encode((root / ('sample-test.wav' if chinese else 'sample-english.wav')).read_bytes()).decode('ascii')
    samples = PcmDecoder().decode(data)
    t = clock()
    original = recognizer.recognize(samples)
    stt = clock() - t
    if not original:
        raise RuntimeError('No speech recognized')
    t = clock()
    translated = ArgosTranslator(pair).translate(original)
    mt = clock() - t
    if not translated:
        raise RuntimeError('No translation')
    t = clock()
    original2 = recognizer.recognize(samples)
    stt_warm = clock() - t
    t = clock()
    ArgosTranslator(pair).translate(original2)
    mt_warm = clock() - t
    print(json.dumps({'imports_ms': round(imports*1000), 'whisper_load_ms': round(model*1000), 'stt_cold_ms': round(stt*1000), 'mt_cold_ms': round(mt*1000), 'stt_warm_ms': round(stt_warm*1000), 'mt_warm_ms': round(mt_warm*1000)}))
else:
    def command(args):
        start = clock()
        p = subprocess.run(args, capture_output=True, text=True, timeout=120, check=True)
        return round((clock()-start)*1000), p.stdout.strip()
    python_start, _ = command([sys.executable, '-c', 'pass'])
    capability, _ = command([sys.executable, str(root / 'speech-worker' / 'process_audio.py'), '--capabilities'])
    total, output = command([sys.executable, __file__, '--child', 'zh' if '--zh' in sys.argv else 'en'])
    print(json.dumps({'python_start_ms': python_start, 'capability_ms': capability, 'diagnostic_child_ms': total, 'stages': json.loads(output)}))
