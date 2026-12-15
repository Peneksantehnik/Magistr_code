from pathlib import Path
from random import Random
import argparse
p=argparse.ArgumentParser();p.add_argument('--seed',type=int,default=22);r=Random(p.parse_args().seed);cells=[]
for y in range(12):
    half=[r.random()<.55 for x in range(6)];row=half+half[::-1];assert row==row[::-1]
    for x,on in enumerate(row):
        if on:cells.append(f'<rect x="{x}" y="{y}" width="1" height="1"/>')
Path('sprite.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240" viewBox="0 0 12 12" fill="#7546cb">'+''.join(cells)+'</svg>')
print('Клеток:',len(cells))
