from pathlib import Path
import argparse
p=argparse.ArgumentParser();p.add_argument('speed',type=float,nargs='?',default=10)
v=p.parse_args().speed
if not 0<v<=50:p.error('Скорость должна быть от 0 до 50')
g=9.81;end=2*v/g;peak=v*v/(2*g);points=[]
for i in range(101):
    t=end*i/100;h=v*t-g*t*t/2;points.append(f'{20+3*i},{180-150*h/peak:.2f}')
assert abs(v*end-g*end*end/2)<1e-8
svg='<svg xmlns="http://www.w3.org/2000/svg" width="340" height="220"><path d="M20 20V180H320" fill="none" stroke="#444"/><polyline fill="none" stroke="#2663eb" points="'+' '.join(points)+'"/></svg>'
Path('height.svg').write_text(svg)
print(f'{end:.3f} s; {peak:.3f} m')
