import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient
import gemini_gateway
from stream_errors import public_error, StreamError


class StreamErrorTest(unittest.TestCase):
    def test_known_failures(self):
        for code, expected in [(403, StreamError.ACCESS), (429, StreamError.LIMIT),
                               (503, StreamError.BUSY), (504, StreamError.TIMEOUT)]:
            error = Exception('private')
            error.response = SimpleNamespace(status_code=code)
            self.assertEqual(public_error(error), expected)
        self.assertEqual(public_error(ValueError('private')), StreamError.UNKNOWN)

    def test_live_limit_is_safe_and_releases_slot(self):
        app = FastAPI()
        origin = 'http://127.0.0.1:5173'
        gemini_gateway.register(app, lambda token: token == 'fixture', {origin})
        headers = {'host': '127.0.0.1:8766', 'origin': origin}
        with patch('gemini_live.api_key', return_value='fixture'), \
                patch('gemini_live.connect', side_effect=Exception('RESOURCE_EXHAUSTED private')), \
                TestClient(app).websocket_connect('/gemini-ws', headers=headers) as ws:
            ws.send_json({'direction': 'INBOUND', 'token': 'fixture'})
            self.assertEqual(ws.receive_json()['type'], 'LOADING')
            self.assertEqual(ws.receive_json(), {'type': 'ERROR', 'code': 'GEMINI_LIMIT'})
            self.assertEqual(ws.receive()['type'], 'websocket.close')
        self.assertFalse(gemini_gateway._active)
