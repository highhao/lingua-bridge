"""Supported model-code mapping. A pair exists here only after its adapters are configured."""
from dataclasses import dataclass


@dataclass(frozen=True)
class LanguagePair:
    source_code: str
    target_code: str
    recognition_code: str
    translation_source_code: str
    translation_target_code: str


SUPPORTED_PAIRS = {
    ("zh-TW", "en"): LanguagePair("zh-TW", "en", "zh", "zh", "en"),
    ("en", "zh-TW"): LanguagePair("en", "zh-TW", "en", "en", "zh"),
}
