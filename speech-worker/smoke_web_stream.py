"""Local authenticated WebSocket smoke test with public sample audio; no content/token output."""
import asyncio
import json
import os
import urllib.request
import wave
from pathlib import Path
import numpy as np
import websockets

root = Path(__file__).resolve().parents[1]
ws_url = 'ws://127.0.0.1:5173/stream-ws' if os.getenv('STREAM_TEST_PROXY') == '1' else 'ws://127.0.0.1:8766/stream-ws'


async def test():
    token = json.load(urllib.request.urlopen('http://127.0.0.1:8081/api/v1/bootstrap', timeout=5))['token']
    try:
        async with websockets.connect(ws_url, origin='https://unauthorized.example', max_size=12000):
            raise AssertionError('Invalid Origin was not rejected')
    except websockets.exceptions.InvalidStatus as error:
        assert error.response.status_code == 403
    async with websockets.connect(ws_url, origin='http://127.0.0.1:5173', max_size=12000) as ws:
        await ws.send(json.dumps({'token': 'invalid', 'direction': 'INBOUND', 'language': 'en'}))
        try:
            await ws.recv()
            raise AssertionError('Invalid token was not rejected')
        except websockets.ConnectionClosed as error:
            assert error.code == 1008
    for direction, language, sample in [('INBOUND', 'en', 'sample-english.wav'), ('OUTBOUND', 'zh-TW', 'sample-test.wav')]:
      async with websockets.connect(ws_url, origin='http://127.0.0.1:5173', max_size=12000) as ws:
        await ws.send(json.dumps({'token': token, 'direction': direction, 'language': language}))
        assert json.loads(await asyncio.wait_for(ws.recv(), 15))['type'] == 'LOADING'
        assert json.loads(await asyncio.wait_for(ws.recv(), 30))['type'] == 'READY'
        with wave.open(str(root / sample), 'rb') as wav:
            audio = np.frombuffer(wav.readframes(wav.getnframes()), dtype='<i2').astype(np.float32) / 32768
        async def send():
            for offset in range(0, len(audio), 2560):
                await ws.send(audio[offset:offset+2560].astype('<f4').tobytes())
                await asyncio.sleep(.16)
            for _ in range(10):
                await ws.send(np.zeros(2560, dtype='<f4').tobytes())
                await asyncio.sleep(.16)
            await ws.send('STOP')
        task = asyncio.create_task(send())
        types = set()
        try:
            while True:
                event = json.loads(await asyncio.wait_for(ws.recv(), 35))
                types.add(event['type'])
        except websockets.ConnectionClosedOK:
            pass
        await task
        assert {'PARTIAL', 'FINAL', 'TRANSLATED'}.issubset(types), types
        print(f'PASS: {direction} partial, final and translated events received.')
    print('PASS: invalid token rejected.')
    print('PASS: invalid Origin rejected.')


asyncio.run(test())
