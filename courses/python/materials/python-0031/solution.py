from pathlib import Path
pixels = bytearray()
for y in range(4):
    for x in range(6):
        if x < 3:
            pixels.extend((30,180,80))
        else:
            pixels.extend((105,45,180))
path = Path('stripe.ppm')
path.write_bytes(b'P6 6 4 255\n' + pixels)
head, rgb = path.read_bytes().split(b'\n', 1)
assert head == b'P6 6 4 255' and len(rgb) == 72
assert tuple(rgb[:3]) == (30,180,80) and tuple(rgb[-3:]) == (105,45,180)
print('stripe.ppm:', len(rgb), 'байта пикселей')
