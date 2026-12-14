import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

import gemini_gateway


class GeminiGatewayTest(unittest.TestCase):
    def setUp(self):
        app = FastAPI()
        gemini_gateway.register(app, lambda token: token == 'test-token', {'http://127.0.0.1:5173'})
        self.client = TestClient(app, base_url='http://127.0.0.1:8766')

    def test_wrong_origin_is_rejected(self):
        with self.assertRaises(WebSocketDisconnect):
            with self.client.websocket_connect('/gemini-ws', headers={'origin': 'http://example.invalid', 'host': '127.0.0.1:8766'}):
                pass

    def test_wrong_host_is_rejected(self):
        with self.assertRaises(WebSocketDisconnect):
            with self.client.websocket_connect('/gemini-ws', headers={'origin': 'http://127.0.0.1:5173', 'host': 'example.invalid:8766'}):
                pass

    def test_wrong_token_is_rejected(self):
        with self.client.websocket_connect('/gemini-ws', headers={'origin': 'http://127.0.0.1:5173', 'host': '127.0.0.1:8766'}) as websocket:
            websocket.send_json({'token': 'wrong', 'direction': 'OUTBOUND'})
            with self.assertRaises(WebSocketDisconnect):
                websocket.receive_json()

    def test_missing_key_reports_error_without_connecting(self):
        with patch('gemini_live.api_key', return_value=''), patch('gemini_live.connect') as connect:
            with self.client.websocket_connect('/gemini-ws', headers={'origin': 'http://127.0.0.1:5173', 'host': '127.0.0.1:8766'}) as websocket:
                websocket.send_json({'token': 'test-token', 'direction': 'OUTBOUND'})
                self.assertEqual(websocket.receive_json(), {'type': 'ERROR', 'code': 'KEY_MISSING'})
            connect.assert_not_called()

    def test_direction_slots_and_release(self):
        targets = []

        async def hold(socket, key, target):
            targets.append(target)
            await socket.receive()

        def open_stream():
            ws = self.client.websocket_connect('/gemini-ws', headers={
                'origin': 'http://127.0.0.1:5173', 'host': '127.0.0.1:8766'})
            return ws

        def begin(ws, direction):
            ws.send_json({'token': 'test-token', 'direction': direction})
            return ws.receive_json()

        with patch('gemini_live.api_key', return_value='mock'), patch('gemini_session.run', hold):
            with open_stream() as first, open_stream() as second:
                self.assertEqual(begin(first, 'OUTBOUND')['type'], 'LOADING')
                with open_stream() as duplicate:
                    self.assertEqual(begin(duplicate, 'OUTBOUND')['code'], 'DIRECTION_BUSY')
                self.assertEqual(begin(second, 'INBOUND')['type'], 'LOADING')
                with open_stream() as third:
                    self.assertEqual(begin(third, 'INBOUND')['code'], 'DIRECTION_BUSY')
                first.send_text('STOP')
                second.send_text('STOP')
                self.assertEqual(first.receive()['type'], 'websocket.close')
                self.assertEqual(second.receive()['type'], 'websocket.close')
            self.assertFalse(gemini_gateway._active)
            self.assertEqual(targets, ['en', 'zh-TW'])

    def test_invalid_direction_is_rejected_before_provider_connection(self):
        with patch('gemini_live.connect') as connect:
            with self.client.websocket_connect('/gemini-ws', headers={'origin': 'http://127.0.0.1:5173', 'host': '127.0.0.1:8766'}) as websocket:
                websocket.send_json({'token': 'test-token', 'direction': 'INVALID'})
                with self.assertRaises(WebSocketDisconnect):
                    websocket.receive_json()
            connect.assert_not_called()


if __name__ == '__main__':
    unittest.main()
