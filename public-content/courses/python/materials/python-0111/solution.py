from PIL import Image,ImageDraw
from math import sin,tau
import argparse
p=argparse.ArgumentParser();p.add_argument('--amplitude',type=int,default=24,choices=range(1,46));a=p.parse_args();frames=[]
for i in range(24):
    im=Image.new('RGB',(240,96),'#142131');d=ImageDraw.Draw(im)
    d.line([(x,48+a.amplitude*sin(tau*(x/100-i/24))) for x in range(240)],fill='#75e6da',width=3)
    frames.append(im)
frames[0].save('wave.gif',save_all=True,append_images=frames[1:],duration=70,loop=0)
with Image.open('wave.gif') as im:assert im.n_frames==24
print('24 кадра')
