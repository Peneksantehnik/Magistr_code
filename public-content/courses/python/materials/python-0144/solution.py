from collections import Counter
from PIL import Image,ImageDraw
start={(2,1),(3,2),(1,3),(2,3),(3,3)}
cells=start.copy();frames=[]
for t in range(16):
    if t==4:assert cells=={(x+1,y+1) for x,y in start}
    im=Image.new('RGB',(192,192),'#152238');d=ImageDraw.Draw(im)
    for x,y in cells:d.rectangle((x*12,y*12,x*12+10,y*12+10),fill='#6ce0a1')
    frames.append(im)
    counts=Counter((x+dx,y+dy) for x,y in cells for dx in (-1,0,1) for dy in (-1,0,1) if (dx,dy)!=(0,0))
    cells={s for s,n in counts.items() if 0<=s[0]<16 and 0<=s[1]<16 and (n==3 or n==2 and s in cells)}
frames[0].save('glider.gif',save_all=True,append_images=frames[1:],duration=110,loop=0)
print('Планер: 16 состояний')
