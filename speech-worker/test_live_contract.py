"""Offline acceptance through FastAPI, with synthetic PCM and a deterministic provider."""
import asyncio
import unittest
from contextlib import asynccontextmanager
from types import SimpleNamespace as Record
from unittest.mock import patch

import numpy as np
from fastapi import FastAPI
from fastapi.testclient import TestClient

import gemini_gateway

ORIGIN = 'http://127.0.0.1:5173'
HEADERS = {'origin': ORIGIN, 'host': '127.0.0.1:8766'}
PHRASES = {'en': ('改週六。', 'Make it Saturday.'), 'zh-TW': ('Saturday?', '週六嗎？')}


class AudioFixture:
    def __init__(self, target):
        self.target = target
        self.frames = asyncio.Queue()

    async def send_realtime_input(self, audio=None, audio_stream_end=False):
        if audio_stream_end:
            return
        if audio.mime_type != 'audio/pcm;rate=16000' or len(audio.data) != 2560:
            raise ValueError('unexpected PCM format')
        await self.frames.put(audio.data)

    async def receive(self):
        await self.frames.get()
        original, translated = PHRASES[self.target]
        part = Record(inline_data=Record(data=bytes(480)))
        yield Record(go_away=False, server_content=Record(
            input_transcription=Record(text=original, finished=True),
            output_transcription=Record(text=translated, finished=True),
            model_turn=Record(parts=[part])))


@asynccontextmanager
async def connect_fixture(key, target):
    yield AudioFixture(target)


class LiveContractTest(unittest.TestCase):
    def setUp(self):
        app = FastAPI()
        gemini_gateway.register(app, lambda token: token == 'fixture', {ORIGIN})
        self.client = TestClient(app)
        self.enterContext(patch('gemini_live.api_key', return_value='fixture'))
        self.enterContext(patch('gemini_live.connect', new=connect_fixture))

    def open_stream(self, ws, direction):
        ws.send_json({'token': 'fixture', 'direction': direction})
        for state in ['LOADING', 'READY']:
            self.assertEqual(ws.receive_json(), {'type': state})

    def test_both_directions_and_stop(self):
        with self.client.websocket_connect('/gemini-ws', headers=HEADERS) as incoming, \
                self.client.websocket_connect('/gemini-ws', headers=HEADERS) as outgoing:
            self.open_stream(incoming, 'INBOUND')
            self.open_stream(outgoing, 'OUTBOUND')
            for ws, target in [(outgoing, 'en'), (incoming, 'zh-TW')]:
                ws.send_bytes(np.full(1280, 0.1, dtype='<f4').tobytes())
                original, translated = PHRASES[target]
                self.assertEqual(ws.receive_json(), dict(type='ORIGINAL', text=original, finished=True))
                if target == 'en':
                    self.assertEqual(ws.receive_json(), dict(type='LOCAL_ZH', id=1, text=original))
                    self.assertEqual(ws.receive_json(), dict(type='LOCAL_ZH', id=2, text=''))
                self.assertEqual(ws.receive_json(), dict(type='TRANSLATED', text=translated, finished=True))
                self.assertEqual(ws.receive_bytes(), bytes(480))
                ws.send_text('STOP')
                self.assertEqual(ws.receive()['type'], 'websocket.close')
        self.assertFalse(gemini_gateway._active)

    def test_invalid_frame_fails_and_releases_slot(self):
        with self.client.websocket_connect('/gemini-ws', headers=HEADERS) as ws:
            self.open_stream(ws, 'OUTBOUND')
            ws.send_bytes(b'bad')
            self.assertEqual(ws.receive_json(), dict(type='ERROR', code='STREAM_FAILED'))
            self.assertEqual(ws.receive()['type'], 'websocket.close')
        self.assertFalse(gemini_gateway._active)
