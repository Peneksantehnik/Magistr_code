import argparse
from math import cos,sin
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--right',type=float,default=1.4);a=p.parse_args()
if not .2<=a.right<=1.8:p.error('Ожидается скорость 0.2–1.8')
x=y=angle=0; points=[]
for left,right,steps in [(1,1,35),(.6,a.right,35),(0,0,4)]:
    if not (left or right):before=(x,y,angle)
    for i in range(steps):
        velocity=(left+right)/2; angle+=(right-left)*.04
        x+=velocity*cos(angle)*.04;y+=velocity*sin(angle)*.04
        points.append(f'{40+90*x:.2f},{145-90*y:.2f}')
assert (x,y,angle)==before
Path('cart.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="370" height="200"><polyline fill="none" stroke="#286bd0" stroke-width="3" points="'+' '.join(points)+'"/></svg>')
print(f'Угол {angle:.2f}; стоп подтверждён')
