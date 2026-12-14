"""Convert a local public test recording to the prototype's bounded PCM WAV."""
from pathlib import Path
import wave
import av

root = Path(__file__).resolve().parents[1]
source = root.parent / 'packages' / 'jfk.flac'
destination = root / 'sample-english.wav'
container = av.open(str(source))
resampler = av.AudioResampler(format='s16', layout='mono', rate=16000)
data = bytearray()
for frame in container.decode(audio=0):
    for converted in resampler.resample(frame):
        data.extend(bytes(converted.planes[0])[:converted.samples * 2])
    if len(data) >= 16000 * 2 * 8:
        break
container.close()
with wave.open(str(destination), 'wb') as output:
    output.setnchannels(1)
    output.setsampwidth(2)
    output.setframerate(16000)
    output.writeframes(data[:16000 * 2 * 8])
print('Prepared sample-english.wav (first 8 seconds).')
