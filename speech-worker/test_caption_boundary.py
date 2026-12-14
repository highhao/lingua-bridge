import unittest
from unittest.mock import AsyncMock
from types import SimpleNamespace

import numpy as np

from caption_boundary import CaptionBoundary
from gemini_session import receive_output
from local_captions import LocalCaptions


def frame(level):
    return np.full(2560, level, dtype='<f4').tobytes()


class CaptionBoundaryTest(unittest.IsolatedAsyncioTestCase):
    async def test_long_pause_splits_original_and_local_without_final(self):
        boundary = CaptionBoundary()
        socket = AsyncMock()
        local = LocalCaptions(socket)

        async def receive():
            for text in ['很高興', '很高興認識你。']:
                boundary.observe(frame(0.1))
                transcript = SimpleNamespace(text=text, finished=False)
                content = SimpleNamespace(input_transcription=transcript, model_turn=None)
                yield SimpleNamespace(go_away=False, server_content=content)
                for _ in range(10):
                    boundary.observe(frame(0))
            yield SimpleNamespace(go_away=True)

        await receive_output(socket, SimpleNamespace(receive=receive), 'en', local, boundary)
        events = [call.args[0] for call in socket.send_json.await_args_list]
        self.assertEqual([e['finished'] for e in events if e['type'] == 'ORIGINAL'],
                         [False, True, False])
        rows = {e['id']: e['text'] for e in events if e['type'] == 'LOCAL_ZH' and e['text']}
        self.assertEqual(rows, {1: '很高興', 2: '很高興認識你。'})

    def test_short_pause_and_existing_final_do_not_add_breaks(self):
        for frames, finished in [(3, False), (10, True)]:
            boundary = CaptionBoundary()
            boundary.split_before(dict(text='很高興', finished=finished))
            for _ in range(frames):
                boundary.observe(frame(0.001))
            boundary.observe(frame(0.1))
            self.assertFalse(boundary.split_before(dict(text='認識你', finished=False)))
