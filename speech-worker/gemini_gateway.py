"""Authenticated, local-only Gemini streaming endpoint."""
import asyncio
import contextlib

from fastapi import WebSocket, WebSocketDisconnect

import gemini_live
import gemini_session
from stream_pipeline import Direction, Language
from local_access import is_allowed_connection

_lock = asyncio.Lock()
_active = set()
DIRECTION_TARGETS = {Direction.INBOUND: Language.ZH_TW, Direction.OUTBOUND: Language.EN}


def register(app, token_valid, allowed_origins):
    @app.websocket('/gemini-ws')
    async def stream(websocket: WebSocket):
        if not is_allowed_connection(websocket.headers, allowed_origins):
            await websocket.close(code=1008)
            return
        await websocket.accept()
        admitted = False
        try:
            auth = await asyncio.wait_for(websocket.receive_json(), 5)
            if not isinstance(auth, dict) or not await asyncio.to_thread(token_valid, auth.get('token')):
                await websocket.close(code=1008)
                return
            try:
                direction = Direction(auth.get('direction'))
                target = DIRECTION_TARGETS[direction].value
            except (ValueError, TypeError, KeyError):
                await websocket.close(code=1008)
                return
            key = gemini_live.api_key()
            if not key:
                await websocket.send_json({'type': 'ERROR', 'code': 'KEY_MISSING'})
                await websocket.close(code=1008)
                return
            async with _lock:
                if direction in _active:
                    await websocket.send_json({'type': 'ERROR', 'code': 'DIRECTION_BUSY'})
                    await websocket.close(code=1013)
                    return
                _active.add(direction)
                admitted = True
            await websocket.send_json({'type': 'LOADING'})
            await gemini_session.run(websocket, key, target)
        except (WebSocketDisconnect, asyncio.CancelledError):
            pass
        except Exception:
            # Do not log provider errors: they may contain credentials or speech.
            with contextlib.suppress(Exception):
                await websocket.send_json({'type': 'ERROR', 'code': 'STREAM_FAILED'})
        finally:
            if admitted:
                async with _lock:
                    _active.discard(direction)
            with contextlib.suppress(Exception):
                await websocket.close()
