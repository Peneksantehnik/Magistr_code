from math import sin,pi,sqrt,radians
import argparse
def period(angle,dt):
    x=radians(angle);v=0;cross=[]
    for k in range(1,round(8/dt)+1):
        old=x;v-=9.81*sin(x)*dt;x+=v*dt
        if old*x<0:cross.append((k-1+abs(old)/(abs(old)+abs(x)))*dt)
        if len(cross)==2:return 2*(cross[1]-cross[0])
    raise RuntimeError('Нет двух пересечений')
p=argparse.ArgumentParser();p.add_argument('--dt',type=float,default=.002);dt=p.parse_args().dt
if not .001<=dt<=.02:p.error('Шаг .001–.02')
times=[period(a,dt) for a in (5,30,80)];assert times[0]<times[1]<times[2]
print('Малый угол:',round(2*pi/sqrt(9.81),4))
print(*[round(x,4) for x in times])
