"""Authenticated browser subscription for local hotkey events."""
import asyncio
import contextlib

from fastapi import WebSocket, WebSocketDisconnect
from local_access import is_allowed_connection


def register(app, token_valid, allowed_origins, hub):
    @app.websocket('/hotkey-ws')
    async def hotkeys(websocket: WebSocket):
        if not is_allowed_connection(websocket.headers, allowed_origins):
            await websocket.close(code=1008)
            return
        await websocket.accept()
        queue = None
        receive_task = None
        next_event = None
        try:
            auth = await asyncio.wait_for(websocket.receive_json(), 5)
            if not isinstance(auth, dict) or not await asyncio.to_thread(token_valid, auth.get('token')):
                await websocket.close(code=1008)
                return
            queue = hub.subscribe()
            if queue is None:
                await websocket.close(code=1013)
                return
            await websocket.send_json({'type': 'HOTKEY_STATUS', 'status': hub.status})
            receive_task = asyncio.create_task(websocket.receive())
            next_event = asyncio.create_task(queue.get())
            while True:
                done, _ = await asyncio.wait((receive_task, next_event), return_when=asyncio.FIRST_COMPLETED)
                if receive_task in done:
                    if receive_task.result().get('type') == 'websocket.disconnect':
                        break
                    receive_task = asyncio.create_task(websocket.receive())
                if next_event in done:
                    await websocket.send_json(next_event.result())
                    next_event = asyncio.create_task(queue.get())
        except (WebSocketDisconnect, asyncio.TimeoutError, ValueError):
            pass
        finally:
            if queue:
                hub.unsubscribe(queue)
            for task in (receive_task, next_event):
                if task:
                    task.cancel()
                    with contextlib.suppress(asyncio.CancelledError):
                        await task
            with contextlib.suppress(Exception):
                await websocket.close()
