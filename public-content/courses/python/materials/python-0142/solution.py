from pathlib import Path
from random import Random
import argparse
p=argparse.ArgumentParser();p.add_argument('--seed',type=int,default=42);a=p.parse_args()
r=Random(a.seed);ends=[];plots=[]
min_y,max_y=0,190
for i in range(100):
    x=0;coords=[]
    for step in range(51):
        y=92-3*x
        coords.append(f'{18+6*step},{y}')
        if i<10:
            min_y=min(min_y,y-4)
            max_y=max(max_y,y+4)
        if step<50:x+=r.choice((-1,1))
    ends.append(x)
    if i<10:plots.append('<polyline points="'+' '.join(coords)+'" fill="none" stroke="#4865a3" opacity=".38"/>')
height=max_y-min_y
view_box=f' viewBox="0 {min_y} 340 {height}"' if (min_y,max_y)!=(0,190) else ''
Path('walks.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="340" height="{height}"{view_box}>'+''.join(plots)+'</svg>',encoding='utf-8')
print(f'Серий {len(ends)}; среднее {sum(ends)/100:.2f}; квадрат {sum(x*x for x in ends)/100:.2f}')
