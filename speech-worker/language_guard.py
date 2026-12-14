"""Conservative script mismatch guard, not language detection or mixed-speech translation."""
import re
from stream_pipeline import Language

_HAN = re.compile(r'[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]')
_LATIN = re.compile(r'[A-Za-z]')


def supported_input(text: str, configured: Language) -> bool:
    han = bool(_HAN.search(text))
    latin = bool(_LATIN.search(text))
    if configured is Language.EN:
        return latin and not han
    if configured is Language.ZH_TW:
        return han and not latin
    return False
