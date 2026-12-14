import unittest
from unittest.mock import AsyncMock, patch

from local_captions import LocalCaptions, UNAVAILABLE


class LocalCaptionTest(unittest.IsolatedAsyncioTestCase):
    async def test_mixed_fragments_stay_in_order(self):
        socket = AsyncMock()
        captions = LocalCaptions(socket)
        await captions.append(dict(text="It's gre", finished=False))
        await captions.append(dict(text="at.哈囉。Nice to meet you.", finished=True))
        self.assertEqual(captions.pending.get_nowait(), (1, "It's great."))
        self.assertEqual(captions.pending.get_nowait(), (3, "Nice to meet you."))
        socket.send_json.assert_any_await(dict(type="LOCAL_ZH", id=2, text="哈囉。"))

    async def test_overflow_does_not_block_chinese(self):
        socket = AsyncMock()
        captions = LocalCaptions(socket)
        await captions.append(dict(text="Hello!" * 5 + "你好。", finished=True))
        self.assertEqual(captions.pending.qsize(), 4)
        socket.send_json.assert_any_await(dict(type="LOCAL_ZH", id=5, text=UNAVAILABLE))
        socket.send_json.assert_any_await(dict(type="LOCAL_ZH", id=6, text="你好。"))
