from PIL import Image
a = Image.new('RGB', (32, 32), 'black')
b = a.copy()
a.putpixel((16, 16), (255, 255, 255))
a.save('blink.gif', save_all=True, append_images=[b], duration=300, loop=0)
