"""Local streaming pipeline core; no HTTP, WebSocket, devices or implicit language detection."""
import asyncio
from dataclasses import dataclass
from enum import Enum
from typing import Callable
from uuid import uuid4


class Direction(str, Enum):
    INBOUND = 'INBOUND'
    OUTBOUND = 'OUTBOUND'


class Language(str, Enum):
    EN = 'en'
    ZH_TW = 'zh-TW'
    UNKNOWN = 'unknown'


class EventType(str, Enum):
    PARTIAL = 'PARTIAL'
    FINAL = 'FINAL'
    TRANSLATED = 'TRANSLATED'
    SKIPPED = 'SKIPPED'
    LANGUAGE_UNCERTAIN = 'LANGUAGE_UNCERTAIN'
    FAILED = 'FAILED'


@dataclass(frozen=True)
class Event:
    direction: Direction
    utterance_id: str
    revision: int
    type: EventType
    language: Language
    text: str = ''


class StreamPipeline:
    """One directional stream; a separate instance is required for each direction.

    The caller feeds recognized hypotheses and supplies an explicit trusted language.
    UNKNOWN never gets translated. Audio transport and language detection are separate.
    """
    def __init__(self, direction: Direction, translate: Callable[[str, Language], str], emit: Callable[[Event], None], queue_size: int = 2):
        if queue_size < 1:
            raise ValueError('queue_size must be positive')
        self._direction, self._translate, self._emit = direction, translate, emit
        self._queue = asyncio.Queue(maxsize=queue_size)
        self._utterance_id, self._revision, self._last = str(uuid4()), 0, ''
        self._task = None
        self._closed = False

    def start(self):
        if self._task or self._closed:
            raise RuntimeError('Pipeline cannot be started')
        self._task = asyncio.create_task(self._run())

    def accept(self, text: str, final: bool, language: Language):
        if not self._task or self._closed:
            raise RuntimeError('Pipeline is not running')
        text = text.strip()
        if not text:
            return
        if text == self._last and not final:
            return
        self._last = text
        self._revision += 1
        self._emit(Event(self._direction, self._utterance_id, self._revision, EventType.FINAL if final else EventType.PARTIAL, language, text))
        if not final:
            return
        if language == Language.UNKNOWN:
            self._emit(Event(self._direction, self._utterance_id, self._revision, EventType.LANGUAGE_UNCERTAIN, language))
        else:
            try:
                self._queue.put_nowait((self._utterance_id, self._revision, language, text))
            except asyncio.QueueFull:
                self._emit(Event(self._direction, self._utterance_id, self._revision, EventType.SKIPPED, language))
        self._utterance_id, self._revision, self._last = str(uuid4()), 0, ''

    async def _run(self):
        while True:
            utterance_id, revision, language, text = await self._queue.get()
            try:
                result = await asyncio.to_thread(self._translate, text, language)
                if not self._closed:
                    self._emit(Event(self._direction, utterance_id, revision, EventType.TRANSLATED, language, result))
            except Exception:
                if not self._closed:
                    self._emit(Event(self._direction, utterance_id, revision, EventType.FAILED, language))
            finally:
                self._queue.task_done()

    async def close(self):
        self._closed = True
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        while not self._queue.empty():
            self._queue.get_nowait()
            self._queue.task_done()

    async def drain(self, timeout: float):
        """Wait for accepted translations; raises TimeoutError when not completed."""
        if timeout <= 0:
            raise ValueError('timeout must be positive')
        await asyncio.wait_for(self._queue.join(), timeout)
