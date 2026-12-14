import unittest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

import hotkey_gateway
from hotkey_hub import HotkeyHub


class HotkeyGatewayTest(unittest.TestCase):
    def setUp(self):
        app = FastAPI()
        self.hub = HotkeyHub()
        self.hub.start = lambda: None
        self.hub.stop = lambda: None
        hotkey_gateway.register(app, lambda token: token == 'test-token', {'http://127.0.0.1:5173'}, self.hub)
        self.client = TestClient(app)
        self.headers = {'origin': 'http://127.0.0.1:5173', 'host': '127.0.0.1:8766'}

    def test_wrong_token_cannot_subscribe(self):
        with self.client.websocket_connect('/hotkey-ws', headers=self.headers) as websocket:
            websocket.send_json({'token': 'wrong'})
            with self.assertRaises(WebSocketDisconnect):
                websocket.receive_json()

    def test_authorized_client_gets_status_and_is_cleaned_up(self):
        with self.client.websocket_connect('/hotkey-ws', headers=self.headers) as websocket:
            websocket.send_json({'token': 'test-token'})
            self.assertEqual(websocket.receive_json(), {'type': 'HOTKEY_STATUS', 'status': 'UNAVAILABLE'})
        self.assertFalse(self.hub._listeners)

    def test_exclusive_control_released_on_disconnect(self):
        first = self.hub.subscribe()
        self.assertIsNone(self.hub.subscribe())
        self.hub.unsubscribe(first)
        self.assertIsNotNone(self.hub.subscribe())

    def test_wrong_origin_cannot_connect(self):
        headers = {'origin': 'http://example.invalid', 'host': '127.0.0.1:8766'}
        with self.assertRaises(WebSocketDisconnect):
            with self.client.websocket_connect('/hotkey-ws', headers=headers):
                pass


if __name__ == '__main__':
    unittest.main()
