import asyncio
import threading
import unittest
from stream_pipeline import Direction, EventType, Language, StreamPipeline


class PipelineTest(unittest.IsolatedAsyncioTestCase):
    async def test_confirmed_english_is_translated_and_retains_utterance_id(self):
        events = []
        pipeline = StreamPipeline(Direction.INBOUND, lambda text, language: '譯文', events.append)
        pipeline.start()
        pipeline.accept('hello', False, Language.EN)
        pipeline.accept('hello world', True, Language.EN)
        await pipeline.drain(2)
        self.assertEqual([e.type for e in events], [EventType.PARTIAL, EventType.FINAL, EventType.TRANSLATED])
        self.assertEqual(len({e.utterance_id for e in events}), 1)
        self.assertEqual(events[-1].text, '譯文')
        await pipeline.close()

    async def test_partial_revision_and_uncertain_language_does_not_translate(self):
        events, calls = [], []
        pipeline = StreamPipeline(Direction.INBOUND, lambda text, lang: calls.append(text), events.append)
        pipeline.start()
        pipeline.accept('hel', False, Language.UNKNOWN)
        pipeline.accept('hello', False, Language.UNKNOWN)
        pipeline.accept('hello', True, Language.UNKNOWN)
        await asyncio.sleep(0)
        self.assertEqual([e.type for e in events], [EventType.PARTIAL, EventType.PARTIAL, EventType.FINAL, EventType.LANGUAGE_UNCERTAIN])
        self.assertEqual(len({e.utterance_id for e in events}), 1)
        self.assertEqual([e.revision for e in events[:3]], [1, 2, 3])
        self.assertEqual(calls, [])
        await pipeline.close()

    async def test_queue_bound_and_shutdown_suppresses_late_output(self):
        gate, started, events = threading.Event(), threading.Event(), []
        def slow(text, language):
            started.set()
            gate.wait(3)
            return 'translation'
        pipeline = StreamPipeline(Direction.INBOUND, slow, events.append, queue_size=1)
        pipeline.start()
        pipeline.accept('first', True, Language.EN)
        self.assertTrue(await asyncio.to_thread(started.wait, 2))
        pipeline.accept('second', True, Language.EN)
        pipeline.accept('third', True, Language.EN)
        self.assertEqual(sum(e.type == EventType.SKIPPED for e in events), 1)
        await pipeline.close()
        gate.set()
        await asyncio.sleep(.05)
        self.assertFalse(any(e.type == EventType.TRANSLATED for e in events))
