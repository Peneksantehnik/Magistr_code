import argparse
p=argparse.ArgumentParser()
p.add_argument('measurements',nargs='*',type=int,default=[40,29,31,28,47,40])
a=p.parse_args()
on=False
for light in a.measurements:
    if not 0<=light<=255:p.error('Освещённость 0–255')
    if light<30:on=True
    elif light>45:on=False
    print(light,'свет' if on else 'темно')
