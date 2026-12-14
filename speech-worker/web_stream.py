"""Local-only experimental streaming gateway. No transcript or audio logging."""
import asyncio
import json
import os
import sys
import urllib.error
import urllib.request
from dataclasses import asdict
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.append(str(root / '.venv-stream' / 'Lib' / 'site-packages'))
import numpy as np
import process_audio  # configures Argos data directories
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from language_config import SUPPORTED_PAIRS
from speech_service import ArgosTranslator
from stream_pipeline import Direction, Language, StreamPipeline
from streaming_recognizer import StreamingRecognizer
from text_normalizer import traditional_text
from language_guard import supported_input
import gemini_gateway
import hotkey_gateway
from hotkey_hub import HotkeyHub
from local_access import is_allowed_connection

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
ALLOWED_ORIGINS = {'http://127.0.0.1:5173'}
_lock = asyncio.Lock()
_model_lock = asyncio.Lock()
_decode_lock = asyncio.Lock()
_warm_lock = asyncio.Lock()
_warmed = set()
_recognizer = None
_clients = 0
MAX_STREAM_SECONDS = 180
IDLE_TIMEOUT_SECONDS = 30
hotkeys = HotkeyHub()


def token_valid(token):
    if not isinstance(token, str) or len(token) > 128:
        return False
    request = urllib.request.Request('http://127.0.0.1:8081/api/v1/languages/gemini-directions', headers={'X-Local-Token': token})
    try:
        with urllib.request.urlopen(request, timeout=8) as response:
            return response.status == 200
    except (OSError, urllib.error.URLError):
        return False


gemini_gateway.register(app, token_valid, ALLOWED_ORIGINS)
hotkey_gateway.register(app, token_valid, ALLOWED_ORIGINS, hotkeys)


@app.on_event('startup')
async def start_hotkeys():
    hotkeys.configure(asyncio.get_running_loop())


@app.on_event('shutdown')
async def stop_hotkeys():
    hotkeys.stop()


async def get_recognizer():
    global _recognizer
    async with _model_lock:
        if _recognizer is None:
            _recognizer = await asyncio.to_thread(StreamingRecognizer, root / 'models' / 'sherpa-zh-en-small')
        return _recognizer


async def receive_before_deadline(websocket, deadline):
    """Return LIMIT at the total deadline; raise TimeoutError on idle."""
    remaining = deadline - asyncio.get_running_loop().time()
    if remaining <= 0:
        return {'text': 'LIMIT'}
    try:
        return await asyncio.wait_for(websocket.receive(), min(IDLE_TIMEOUT_SECONDS, remaining))
    except asyncio.TimeoutError:
        if asyncio.get_running_loop().time() >= deadline:
            return {'text': 'LIMIT'}
        raise


@app.websocket('/stream-ws')
async def stream(websocket: WebSocket):
    global _clients
    if not is_allowed_connection(websocket.headers, ALLOWED_ORIGINS):
        await websocket.close(code=1008)
        return
    await websocket.accept()
    admitted = False
    pipeline = None
    sender = None
    try:
        auth = await asyncio.wait_for(websocket.receive_json(), 5)
        if not isinstance(auth, dict) or not await asyncio.to_thread(token_valid, auth.get('token')):
            await websocket.close(code=1008)
            return
        direction = Direction(auth.get('direction'))
        language = Language(auth.get('language'))
        if language not in (Language.EN, Language.ZH_TW):
            await websocket.close(code=1008)
            return
        async with _lock:
            if _clients >= 2:
                await websocket.close(code=1013)
                return
            _clients += 1
            admitted = True
        await websocket.send_json({'type': 'LOADING'})
        recognizer = await get_recognizer()
        source = recognizer.new_stream()
        target = 'en' if language == Language.ZH_TW else 'zh-TW'
        translator = ArgosTranslator(SUPPORTED_PAIRS[(language.value, target)])
        async with _warm_lock:
            if language not in _warmed:
                await asyncio.to_thread(translator.translate, '你好' if language == Language.ZH_TW else 'Hello')
                _warmed.add(language)
        output = asyncio.Queue(maxsize=128)

        def emit(event):
            payload = asdict(event)
            payload['direction'] = event.direction.value
            payload['language'] = event.language.value
            payload['type'] = event.type.value
            try:
                output.put_nowait(payload)
            except asyncio.QueueFull:
                # Fail closed if the UI cannot consume events instead of accumulating transcripts.
                sender.cancel()

        async def send_events():
            while True:
                await websocket.send_json(await output.get())

        sender = asyncio.create_task(send_events())
        def submit(text, final):
            text = traditional_text(text)
            selected_language = language if not final or supported_input(text, language) else Language.UNKNOWN
            pipeline.accept(text, final, selected_language)

        pipeline = StreamPipeline(direction, lambda text, lang: translator.translate(text), emit)
        pipeline.start()
        await websocket.send_json({'type': 'READY', 'language': language.value, 'max_seconds': MAX_STREAM_SECONDS})
        deadline = asyncio.get_running_loop().time() + MAX_STREAM_SECONDS
        while True:
            message = await receive_before_deadline(websocket, deadline)
            if message.get('type') == 'websocket.disconnect':
                break
            if message.get('text') in ('STOP', 'LIMIT'):
                if message.get('text') == 'LIMIT':
                    await websocket.send_json({'type': 'TIME_LIMIT'})
                async with _decode_lock:
                    update = await asyncio.to_thread(recognizer.finish, source)
                submit(update.text, True)
                try:
                    await pipeline.drain(20)
                    await asyncio.sleep(.05)
                except asyncio.TimeoutError:
                    await websocket.send_json({'type': 'STOP_TIMEOUT'})
                await websocket.close()
                break
            data = message.get('bytes')
            if data is None or len(data) == 0 or len(data) > 10240 or len(data) % 4:
                await websocket.close(code=1003)
                break
            audio = np.frombuffer(data, dtype='<f4')
            if not np.isfinite(audio).all() or np.max(np.abs(audio)) > 1.001:
                await websocket.close(code=1003)
                break
            async with _decode_lock:
                update = await asyncio.to_thread(recognizer.accept, source, audio)
            submit(update.text, update.final)
            if sender.done():
                await websocket.close(code=1013)
                break
    except (WebSocketDisconnect, asyncio.TimeoutError, ValueError, KeyError):
        pass
    finally:
        if pipeline:
            await pipeline.close()
        if sender:
            sender.cancel()
            try:
                await sender
            except (asyncio.CancelledError, Exception):
                pass
        if admitted:
            async with _lock:
                _clients -= 1


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='127.0.0.1', port=8766, access_log=False, ws_max_size=12000, ws_max_queue=4)
