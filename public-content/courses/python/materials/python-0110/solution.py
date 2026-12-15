import argparse
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--rule',type=int,default=90)
rule=p.parse_args().rule
if not 0<=rule<=255:p.error('Ожидается число 0–255')
row=[0]*41;row[20]=1;rectangles=[]
for y in range(30):
    for x,state in enumerate(row):
        if state:rectangles.append(f'<rect x="{x}" y="{y}" width="1" height="1"/>')
    prev=[0]+row+[0]
    row=[(rule>>(4*prev[i]+2*prev[i+1]+prev[i+2]))&1 for i in range(41)]
Path('automaton.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="410" height="300" viewBox="0 0 41 30" fill="#3465ad">'+''.join(rectangles)+'</svg>')
print('Поколений: 30; живых точек:',len(rectangles))
