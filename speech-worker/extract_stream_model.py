"""Extract only known model files; no untrusted archive paths are used."""
from pathlib import Path
import shutil
import tarfile

root = Path(__file__).resolve().parents[1]
archive = root.parent / 'packages' / 'sherpa-zh-en-small.tar.bz2'
destination = root / 'models' / 'sherpa-zh-en-small'
names = {'encoder-epoch-99-avg-1.int8.onnx', 'decoder-epoch-99-avg-1.onnx', 'joiner-epoch-99-avg-1.int8.onnx', 'tokens.txt'}
destination.mkdir(parents=True, exist_ok=True)
with tarfile.open(archive, 'r|bz2') as items:
    for item in items:
        name = Path(item.name).name
        if item.isfile() and name in names and item.name.count('/') == 1:
            with items.extractfile(item) as source, (destination / name).open('wb') as output:
                shutil.copyfileobj(source, output)
            names.remove(name)
            if not names:
                break
if names:
    raise RuntimeError(f'Missing model files: {sorted(names)}')
print('Model files extracted for evaluation.')
