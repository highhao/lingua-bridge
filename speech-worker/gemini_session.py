"""Coordinate one Gemini streaming session; authentication belongs to the gateway."""
import asyncio
import contextlib

import gemini_live
from text_normalizer import traditional_text

MAX_STREAM_SECONDS = 180
IDLE_TIMEOUT_SECONDS = 30


def caption_event(event, transcript, target):
    text = transcript.text or ''
    finished = bool(getattr(transcript, 'finished', False))
    if not text and not finished:
        return None
    chinese = (event == 'TRANSLATED' and target == 'zh-TW') or (event == 'ORIGINAL' and target == 'en')
    if chinese and text:
        text = traditional_text(text)
    return {'type': event, 'text': text, 'finished': finished}


async def receive_output(websocket, session, target):
    while True:
        async for response in session.receive():
            if response.go_away:
                await websocket.send_json({'type': 'ERROR', 'code': 'SESSION_ENDING'})
                return
            content = response.server_content
            if not content:
                continue
            for name, event in (('input_transcription', 'ORIGINAL'), ('output_transcription', 'TRANSLATED')):
                transcript = getattr(content, name, None)
                if transcript and (caption := caption_event(event, transcript, target)):
                    await websocket.send_json(caption)
            if content.model_turn:
                for part in content.model_turn.parts:
                    if part.inline_data and part.inline_data.data:
                        await websocket.send_bytes(part.inline_data.data)


async def run(websocket, key, target):
    async with gemini_live.connect(key, target) as session:
        receiver = asyncio.create_task(receive_output(websocket, session, target))
        try:
            await websocket.send_json({'type': 'READY'})
            deadline = asyncio.get_running_loop().time() + MAX_STREAM_SECONDS
            while not receiver.done():
                remaining = deadline - asyncio.get_running_loop().time()
                if remaining <= 0:
                    await websocket.send_json({'type': 'TIME_LIMIT'})
                    break
                try:
                    message = await asyncio.wait_for(websocket.receive(), min(IDLE_TIMEOUT_SECONDS, remaining))
                except asyncio.TimeoutError:
                    if asyncio.get_running_loop().time() < deadline:
                        raise
                    await websocket.send_json({'type': 'TIME_LIMIT'})
                    break
                if message.get('type') == 'websocket.disconnect':
                    break
                if message.get('text') == 'STOP':
                    await session.send_realtime_input(audio_stream_end=True)
                    break
                await gemini_live.send_audio(session, message.get('bytes'))
            if receiver.done():
                await receiver
        finally:
            receiver.cancel()
            with contextlib.suppress(asyncio.CancelledError, Exception):
                await receiver
