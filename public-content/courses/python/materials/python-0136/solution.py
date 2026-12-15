from math import acos,atan2,cos,sin,hypot
import argparse
p=argparse.ArgumentParser();p.add_argument('xy',type=float,nargs='*',default=[2,1]);v=p.parse_args().xy
if len(v)!=2:p.error('Нужны x и y')
x,y=v; a,b=2,1.5; r=hypot(x,y)
if not abs(a-b)<=r<=a+b:raise SystemExit('Точка недостижима')
angle=acos(max(-1,min(1,(r*r-a*a-b*b)/(2*a*b))))
for elbow in (-angle,angle):
    shoulder=atan2(y,x)-atan2(b*sin(elbow),a+b*cos(elbow))
    xx=a*cos(shoulder)+b*cos(shoulder+elbow)
    yy=a*sin(shoulder)+b*sin(shoulder+elbow)
    e=hypot(x-xx,y-yy);assert e<1e-6
    print('Ошибка меньше 1e-6:',format(e,'.3g'),'локоть:',round(elbow,3))
