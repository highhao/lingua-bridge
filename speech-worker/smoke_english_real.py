"""Opt-in smoke check using the local sample and installed model resources."""
import base64
import json
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
audio = (root / 'sample-english.wav').read_bytes()
request = json.dumps({'source': 'en', 'target': 'zh-TW', 'audio': base64.b64encode(audio).decode('ascii')})
run = subprocess.run([sys.executable, str(root / 'speech-worker' / 'process_audio.py')], input=request, text=True, capture_output=True, timeout=120, check=True)
result = json.loads(run.stdout)
assert result['sourceText'] and result['translatedText'], 'empty recognition or translation'
print(json.dumps(result, ensure_ascii=True))
