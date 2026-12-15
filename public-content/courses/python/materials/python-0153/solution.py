from pathlib import Path
import struct, zlib, sys

def chunk(tag, body):
    return struct.pack('>I',len(body)) + tag + body + struct.pack('>I',zlib.crc32(tag+body))

def make(step):
    scan = b''.join(b'\0'+bytes(255 if (x//step+y//step)%2 else 35 for x in range(32)) for y in range(32))
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',32,32,8,0,0,0,0))+chunk(b'IDAT',zlib.compress(scan))+chunk(b'IEND',b'')

def verify(data):
    at = 8
    count = 0
    while at < len(data):
        size = int.from_bytes(data[at:at+4],'big')
        end = at+8+size
        if zlib.crc32(data[at+4:end]) != int.from_bytes(data[end:end+4],'big'):
            raise ValueError('CRC mismatch')
        at = end+4
        count += 1
    return count

step = int(sys.argv[1]) if len(sys.argv)>1 else 4
if not 1<=step<=16:
    raise SystemExit('Шаг от 1 до 16')
data = make(step)
assert verify(data)==3
bad = bytearray(data)
bad[19] ^= 1
try:
    verify(bad)
except ValueError:
    print('PNG CRC: 3 блока, порча обнаружена')
else:
    raise AssertionError('CRC не сработала')
Path('result.png').write_bytes(data)
