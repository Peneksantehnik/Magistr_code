from PIL import Image, ImageDraw
frames = []
for k in [0, 1, 2, 3, 4, 3, 2, 1]:
    frame = Image.new('RGB', (64, 32), 'white')
    x = k * 14
    ImageDraw.Draw(frame).rectangle((x, 12, x + 7, 19), fill='black')
    frames.append(frame)
frames[0].save('loop.gif', save_all=True, append_images=frames[1:], duration=100, loop=0)
