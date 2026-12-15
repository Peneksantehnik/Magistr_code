from collections import deque
from pathlib import Path
from xml.etree import ElementTree as ET
grid=Path('map.txt').read_text().splitlines()
if not grid or not grid[0] or len(grid)>64 or len(grid[0])>64 or any(len(row)!=len(grid[0]) for row in grid):
    raise SystemExit('Нужна прямоугольная карта не больше 64×64')
cells={(x,y):c for y,row in enumerate(grid) for x,c in enumerate(row) if c in '.SG'}
starts=[k for k,v in cells.items() if v=='S'];goals=[k for k,v in cells.items() if v=='G']
if len(starts)!=1 or len(goals)!=1:raise SystemExit('Нужны ровно один S и один G')
s,g=starts[0],goals[0]; queue=deque([s]); parent={s:None}
while queue and g not in parent:
    x,y=queue.popleft()
    for k in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
        if k in cells and k not in parent:
            parent[k]=(x,y);queue.append(k)
path=[]
if g in parent:
    k=g
    while k is not None:path.append(k);k=parent[k]
svg=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=str(36*len(grid[0])),height=str(36*len(grid)))
for y,row in enumerate(grid):
    for x,c in enumerate(row):
        color=('#2b3040' if c=='#' else '#ed8958' if c in 'SG' else '#66d9b7' if (x,y) in path else '#ebedf2')
        ET.SubElement(svg,'rect',x=str(36*x),y=str(36*y),width='34',height='34',fill=color)
ET.ElementTree(svg).write('route.svg',encoding='utf-8')
print('Шагов:',len(path)-1) if path else print('Маршрута нет')
