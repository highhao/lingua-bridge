import unittest

from caption_replay import CaptionReplay


class ReplayTest(unittest.TestCase):
    def setUp(self):
        self.guard = CaptionReplay()
        self.line = '我很高興見到你。'

    def send(self, text, marker=1, final=False):
        event = self.guard.accept(dict(text=text, finished=final), marker)
        return event['text'] if event else ''

    def test_repeated_messages_and_batched_replays(self):
        self.assertEqual(self.send(self.line * 3), self.line)
        self.assertEqual(self.send(self.line), '')
        self.assertEqual(self.send(self.line, final=True), '')

    def test_fragmented_replay_and_different_ending(self):
        self.send(self.line)
        self.assertEqual(self.send('我很高興') + self.send('見到你。'), '')
        self.assertEqual(self.send('我很高興') + self.send('見到他。'), '我很高興見到他。')

    def test_new_audio_and_independent_channel(self):
        self.send(self.line)
        self.assertEqual(self.send(self.line, marker=2), self.line)
        self.assertEqual(self.send('好。好。'), '好。好。')
