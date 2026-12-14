"""One-shot local transcription/translation worker. Input and output use stdin/stdout."""
import json
import os
import sys
import importlib.util
from language_config import SUPPORTED_PAIRS
from pathlib import Path

root = Path(__file__).resolve().parents[2] / "mvp"
os.environ.setdefault("XDG_DATA_HOME", str(root / "data"))
os.environ.setdefault("XDG_CACHE_HOME", str(root / "cache"))
os.environ.setdefault("XDG_CONFIG_HOME", str(root / "config"))
os.environ.setdefault("ARGOS_CHUNK_TYPE", "MINISBD")

def main():
    from speech_service import ArgosTranslator, PcmDecoder, SpeechService, WhisperRecognizer
    request = json.load(sys.stdin)
    pair = SUPPORTED_PAIRS.get((request["source"], request["target"]))
    if pair is None:
        raise ValueError("unsupported target")
    service = SpeechService(PcmDecoder(), WhisperRecognizer(root / "models" / "whisper", pair), ArgosTranslator(pair))
    result = service.process(request["audio"])
    # ASCII JSON works with Windows legacy console encodings as well as UTF-8.
    print(json.dumps({"sourceText": result.source_text, "translatedText": result.translated_text}))

if __name__ == "__main__":
    try:
        if len(sys.argv) == 2 and sys.argv[1] == "--capabilities":
            metadata_files = (root / "data" / "argos-translate" / "packages").glob("*/metadata.json")
            pairs = []
            for path in metadata_files:
                try:
                    metadata = json.loads(path.read_text(encoding="utf-8"))
                    if (path.parent / "model" / "model.bin").is_file():
                        pairs.append((metadata.get("from_code"), metadata.get("to_code")))
                except (OSError, ValueError):
                    continue
            modules = all(importlib.util.find_spec(name) is not None for name in ("numpy", "faster_whisper", "argostranslate"))
            model = all((root / "models" / "whisper" / name).is_file() for name in ("model.bin", "config.json", "tokenizer.json"))
            configured = [{"source": pair.source_code, "target": pair.target_code}
                          for pair in SUPPORTED_PAIRS.values()
                          if modules and model and (pair.translation_source_code, pair.translation_target_code) in pairs
                          and (pair.target_code != 'zh-TW' or importlib.util.find_spec('opencc') is not None)]
            print(json.dumps({"pairs": configured}))
        else:
            main()
    except Exception:
        print(json.dumps({"error": "speech_processing_failed"}))
        sys.exit(1)
