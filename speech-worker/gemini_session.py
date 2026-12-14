"""Coordinate one Gemini streaming session; authentication belongs to the gateway."""
import asyncio

import gemini_live
from caption_boundary import CaptionBoundary
from caption_replay import CaptionReplay
from local_captions import LocalCaptions
from text_normalizer import traditional_text
from contextlib import asynccontextmanager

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


async def publish_caption(websocket, captions, caption):
    await websocket.send_json(caption)
    if captions and caption['type'] == 'ORIGINAL':
        await captions.append(caption)


async def receive_output(websocket, session, target, captions=None, boundary=None):
    boundary = boundary or CaptionBoundary()
    filters = {kind: CaptionReplay() for kind in ('ORIGINAL', 'TRANSLATED')}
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
                    if event == 'ORIGINAL' and boundary.split_before(caption):
                        boundary_event = {'type': 'ORIGINAL', 'text': '', 'finished': True}
                        final = filters[event].accept(boundary_event, boundary.activity - 1)
                        await publish_caption(websocket, captions, final)
                    accepted = filters[event].accept(caption, boundary.activity)
                    if accepted:
                        await publish_caption(websocket, captions, accepted)
            if content.model_turn:
                for part in content.model_turn.parts:
                    if part.inline_data and part.inline_data.data:
                        await websocket.send_bytes(part.inline_data.data)


@asynccontextmanager
async def open_session(key, target):
    async with asyncio.timeout(15) as timer:
        async with gemini_live.connect(key, target) as session:
            timer.reschedule(None)
            yield session


async def run(websocket, key, target):
    async with open_session(key, target) as session:
        captions = LocalCaptions(websocket) if target == 'en' else None
        boundary = CaptionBoundary()
        tasks = [asyncio.create_task(receive_output(websocket, session, target, captions, boundary))]
        if captions:
            tasks.append(asyncio.create_task(captions.run()))
        receiver = tasks[0]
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
                audio = message.get('bytes')
                await gemini_live.send_audio(session, audio)
                boundary.observe(audio)
            if receiver.done():
                await receiver
        finally:
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
