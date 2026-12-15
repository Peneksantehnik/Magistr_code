from pathlib import Path
from random import Random
import argparse
p=argparse.ArgumentParser();p.add_argument('--seed',type=int,default=42);a=p.parse_args()
r=Random(a.seed);ends=[];plots=[]
for i in range(100):
    x=0;coords=[]
    for step in range(51):
        coords.append(f'{18+6*step},{92-3*x}')
        if step<50:x+=r.choice((-1,1))
    ends.append(x)
    if i<10:plots.append('<polyline points="'+' '.join(coords)+'" fill="none" stroke="#4865a3" opacity=".38"/>')
Path('walks.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="340" height="190">'+''.join(plots)+'</svg>')
print(f'Серий {len(ends)}; среднее {sum(ends)/100:.2f}; квадрат {sum(x*x for x in ends)/100:.2f}')
