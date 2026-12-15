from pathlib import Path
import math, struct, sys

frequency = int(sys.argv[1]) if len(sys.argv)>1 else 440
if not 100 <= frequency <= 1500:
    raise SystemExit('Частота от 100 до 1500 Гц')
rate, frames = 8000,4000
pcm = b''.join(struct.pack('<h', int(4500*math.sin(math.tau*frequency*i/rate))) for i in range(frames))
fmt = struct.pack('<HHIIHH',1,1,rate,rate*2,2,16)
body = b'WAVEfmt '+struct.pack('<I',len(fmt))+fmt+b'data'+struct.pack('<I',len(pcm))+pcm
path = Path('tone.wav')
path.write_bytes(b'RIFF'+struct.pack('<I',len(body))+body)
raw = path.read_bytes()
assert raw[:4]==b'RIFF' and raw[8:12]==b'WAVE'
observed_rate = struct.unpack_from('<I',raw,24)[0]
observed_frames = struct.unpack_from('<I',raw,40)[0]//2
assert observed_rate == 8000 and observed_frames == 4000
print(f'{frequency} Гц / {observed_rate} Гц / {observed_frames} кадров / {observed_frames/observed_rate:.2f} с')
