import asyncio
import unittest
from unittest.mock import patch
import web_stream


class FakeSocket:
    async def receive(self):
        await asyncio.sleep(10)


class DeadlineTest(unittest.IsolatedAsyncioTestCase):
    async def test_total_deadline_returns_limit(self):
        deadline = asyncio.get_running_loop().time() + .02
        self.assertEqual(await web_stream.receive_before_deadline(FakeSocket(), deadline), {'text': 'LIMIT'})

    async def test_idle_timeout_is_not_reported_as_total_limit(self):
        with patch.object(web_stream, 'IDLE_TIMEOUT_SECONDS', .01):
            with self.assertRaises(asyncio.TimeoutError):
                await web_stream.receive_before_deadline(FakeSocket(), asyncio.get_running_loop().time() + 1)
