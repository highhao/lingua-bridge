"""Extract only the model publisher's documented test clip for local evaluation."""
from pathlib import Path
import shutil
import tarfile

root = Path(__file__).resolve().parents[1]
archive = root.parent / 'packages' / 'sherpa-zh-en-small.tar.bz2'
expected = 'sherpa-onnx-streaming-zipformer-small-bilingual-zh-en-2023-02-16/test_wavs/0.wav'
destination = root / 'sample-mixed-publisher.wav'
with tarfile.open(archive, 'r|bz2') as items:
    for item in items:
        if item.name == expected and item.isfile():
            with items.extractfile(item) as source, destination.open('wb') as output:
                shutil.copyfileobj(source, output)
            break
    else:
        raise RuntimeError('Publisher sample missing')
print('Publisher sample extracted for evaluation.')
