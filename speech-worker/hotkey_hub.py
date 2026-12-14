"""Windows-only global hotkeys; events are delivered to authorized local clients."""
import asyncio
import ctypes
import sys
import threading
from ctypes import wintypes


class HotkeyHub:
    KEYS = {1: ('TOGGLE_OUTPUT', 0x79), 2: ('STOP_ALL', 0x7A)}
    MODIFIERS = 0x0002 | 0x0004 | 0x4000  # Control + Shift + no repeat

    def __init__(self):
        self._loop = None
        self._thread = None
        self._thread_id = None
        self._listeners = set()
        self.status = 'UNAVAILABLE'

    def configure(self, loop):
        self._loop = loop

    def start(self):
        if self._thread and self._thread.is_alive():
            return
        if sys.platform != 'win32':
            return
        self.status = 'STARTING'
        self._thread = threading.Thread(target=self._run, name='voice-hotkeys', daemon=True)
        self._thread.start()

    def subscribe(self):
        if self._listeners:
            return None
        queue = asyncio.Queue(maxsize=8)
        self._listeners.add(queue)
        self.start()
        return queue

    def unsubscribe(self, queue):
        self._listeners.discard(queue)
        if not self._listeners:
            self.stop()

    def publish(self, event):
        for queue in tuple(self._listeners):
            if queue.full():
                try:
                    queue.get_nowait()
                except asyncio.QueueEmpty:
                    pass
            queue.put_nowait(event)

    def _run(self):
        user32 = ctypes.windll.user32
        self._thread_id = ctypes.windll.kernel32.GetCurrentThreadId()
        registered = []
        try:
            for identifier, (_, key) in self.KEYS.items():
                if not user32.RegisterHotKey(None, identifier, self.MODIFIERS, key):
                    self._loop.call_soon_threadsafe(self._set_status, 'CONFLICT')
                    return
                registered.append(identifier)
            self._loop.call_soon_threadsafe(self._set_status, 'READY')
            message = wintypes.MSG()
            while user32.GetMessageW(ctypes.byref(message), None, 0, 0) > 0:
                if message.message == 0x0312 and message.wParam in self.KEYS:
                    event = self.KEYS[message.wParam][0]
                    self._loop.call_soon_threadsafe(self.publish, {'type': 'HOTKEY', 'action': event})
        except Exception:
            self._loop.call_soon_threadsafe(self._set_status, 'UNAVAILABLE')
        finally:
            for identifier in registered:
                user32.UnregisterHotKey(None, identifier)

    def _set_status(self, status):
        self.status = status
        self.publish({'type': 'HOTKEY_STATUS', 'status': status})

    def stop(self):
        if self._thread_id and sys.platform == 'win32':
            ctypes.windll.user32.PostThreadMessageW(self._thread_id, 0x0012, 0, 0)
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1)
        self._thread_id = None
        self.status = 'UNAVAILABLE'
