"""Normalize recognized Chinese to Taiwanese Traditional for display and processing."""
from functools import lru_cache


@lru_cache(maxsize=1)
def _converter():
    from opencc import OpenCC
    return OpenCC('s2twp')


def traditional_text(text: str) -> str:
    return _converter().convert(text)
