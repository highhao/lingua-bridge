import asyncio
import unittest
from unittest.mock import AsyncMock, patch

import gemini_session


class GeminiSessionTest(unittest.IsolatedAsyncioTestCase):
    async def test_disconnect_cancels_receiver_and_closes_provider(self):
        class Provider:
            closed = False

            async def __aenter__(self):
                return self

            async def __aexit__(self, *_):
                self.closed = True

            async def receive(self):
                await asyncio.Event().wait()
                yield None

        provider = Provider()
        websocket = AsyncMock()
        websocket.receive.return_value = {'type': 'websocket.disconnect'}
        with patch('gemini_live.connect', return_value=provider):
            await gemini_session.run(websocket, 'test-only', 'en')
        websocket.send_json.assert_any_await({'type': 'READY'})
        self.assertTrue(provider.closed)


if __name__ == '__main__':
    unittest.main()
