"""Optional on-device English captions for the local microphone."""
import asyncio
from functools import lru_cache
from pathlib import Path
import re

from text_normalizer import traditional_text

MODEL = Path(__file__).resolve().parents[1] / 'models/translate-en_zh-1_9'
ENGLISH = re.compile(r"[A-Za-z]+(?:[ ’'\-]+[A-Za-z]+)*[.!?]?")
END = re.compile(r'[。！？!?]+|(?<!\d)\.(?!\d)|\n')
UNAVAILABLE = '〔英文未翻譯，請看原文〕'


@lru_cache(maxsize=1)
def load_model():
    if not (MODEL / 'model/model.bin').is_file():
        return None
    import ctranslate2
    import sentencepiece
    tokenizer = sentencepiece.SentencePieceProcessor(model_file=str(MODEL / 'sentencepiece.model'))
    return tokenizer, ctranslate2.Translator(str(MODEL / 'model'), device='cpu', intra_threads=2)


def translate(text):
    model = load_model()
    if not model:
        return UNAVAILABLE
    tokenizer, translator = model
    text = re.sub(r"\b([Ii]t|[Tt]hat|[Tt]here)[’']s\b", r"\1 is", text)
    tokens = tokenizer.encode(text, out_type=str)
    output = translator.translate_batch([tokens], beam_size=2)[0].hypotheses[0]
    result = traditional_text(''.join(output).replace('▁', ' ')).strip()
    return result if re.search(r'[\u3400-\u9fff]', result) else UNAVAILABLE


class LocalCaptions:
    def __init__(self, websocket):
        self.socket = websocket
        self.pending = asyncio.Queue(maxsize=4)
        self.buffer = ''
        self.sequence = 0

    async def append(self, caption):
        self.buffer += caption['text']
        while self.buffer:
            end = END.search(self.buffer)
            if not end and not caption['finished'] and len(self.buffer) < 240:
                break
            size = min(end.end() if end else len(self.buffer), 240)
            text, self.buffer = self.buffer[:size].strip(), self.buffer[size:]
            if not text:
                continue
            self.sequence += 1
            if not ENGLISH.search(text):
                await self.emit(self.sequence, text)
            elif self.pending.full():
                await self.emit(self.sequence, ENGLISH.sub(UNAVAILABLE, text))
            else:
                await self.emit(self.sequence, ENGLISH.sub('〔翻譯中〕', text))
                self.pending.put_nowait((self.sequence, text))
        await self.emit(self.sequence + 1, ENGLISH.sub('〔辨識中〕', self.buffer))

    async def emit(self, sequence, text):
        await self.socket.send_json({'type': 'LOCAL_ZH', 'id': sequence, 'text': text})

    async def run(self):
        while True:
            sequence, text = await self.pending.get()
            try:
                result = await asyncio.to_thread(ENGLISH.sub, lambda m: translate(m.group()), text)
            except Exception:
                result = ENGLISH.sub(UNAVAILABLE, text)
            await self.emit(sequence, result)
