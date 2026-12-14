"""Gemini Live adapter for the local voice translation prototype."""
import os
from pathlib import Path

import numpy as np

MODEL = 'gemini-4-live-translate'
# TODO: 評估個人聲線校正。驗證長停頓、連續交談與重連後的音色一致性，再考慮恢復即時聲線匹配。
TRANSLATION_VOICE = 'Puck'
ROOT = Path(__file__).resolve().parents[1]
TRANSLATION_CONTEXT = {
    'en': (
        'Translate spoken Taiwanese Mandarin Chinese into natural conversational English. '
        'Speak at a brisk, clear pace. Translate each complete thought as soon as its meaning '
        'is clear, without waiting for the whole paragraph. Avoid unnecessary pauses. '
        'Preserve meaning, names, numbers and negation. Translate only.'
    ),
    'zh-TW': 'Translate English into conversational Taiwanese Mandarin (台灣華語) using Traditional Chinese and everyday Taiwan vocabulary. Use natural Taiwan pronunciation and a brisk conversational pace, with short, fluent phrases and no unnecessary pauses. Preserve meaning, names, numbers and negation. Translate only.',
}


def api_key():
    value = os.environ.get('GEMINI_API_KEY', '').strip()
    if value:
        return value
    path = ROOT / '.env'
    if path.is_file():
        for line in path.read_text(encoding='utf-8-sig').splitlines():
            name, separator, value = line.partition('=')
            if separator and name.strip() == 'GEMINI_API_KEY':
                return value.strip().strip('"\'')
    return ''


def pcm16(data):
    if not data or len(data) > 10240 or len(data) % 4:
        raise ValueError('invalid audio')
    samples = np.frombuffer(data, dtype='<f4')
    if not np.isfinite(samples).all() or np.max(np.abs(samples)) > 1.001:
        raise ValueError('invalid audio')
    return (np.clip(samples, -1, 1) * 32767).astype('<i2').tobytes()


def connect(key, target):
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=key, http_options={'api_version': 'v1beta'})
    config = types.LiveConnectConfig(
        response_modalities=['AUDIO'],
        speech_config=types.SpeechConfig(
            voice_config=types.VoiceConfig(
                prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=TRANSLATION_VOICE)
            )
        ),
        input_audio_transcription=types.AudioTranscriptionConfig(),
        output_audio_transcription=types.AudioTranscriptionConfig(),
        system_instruction=TRANSLATION_CONTEXT[target],
        translation_config=types.TranslationConfig(target_language_code=target, echo_target_language=True),
    )
    return client.aio.live.connect(model=MODEL, config=config)


async def send_audio(session, audio):
    from google.genai import types
    await session.send_realtime_input(audio=types.Blob(data=pcm16(audio), mime_type='audio/pcm;rate=16000'))
