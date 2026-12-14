import asyncio
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

import gemini_session


class LiveDeadlineTest(unittest.IsolatedAsyncioTestCase):
    async def test_deadline_releases_provider_and_receiver(self):
        socket = AsyncMock()
        connection = MagicMock()
        pending = asyncio.Event()

        async def wait_forever(*args):
            await pending.wait()

        socket.receive.side_effect = wait_forever
        with patch('gemini_live.connect', return_value=connection), \
                patch.object(gemini_session, 'MAX_STREAM_SECONDS', 0.03), \
                patch.object(gemini_session, 'receive_output', wait_forever):
            await asyncio.wait_for(gemini_session.run(socket, 'mock', 'en'), 1)

        socket.send_json.assert_awaited_with({'type': 'TIME_LIMIT'})
        connection.__aexit__.assert_awaited_once()
