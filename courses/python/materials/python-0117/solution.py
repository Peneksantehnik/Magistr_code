from math import comb
from random import Random
import argparse
p=argparse.ArgumentParser();p.add_argument('--trials',type=int,default=3000);p.add_argument('--seed',type=int,default=23)
a=p.parse_args();r=Random(a.seed)
if not 0<a.trials<=10000:p.error('Серий: 1–10000')
hits=0
for i in range(a.trials):
    heads=0
    for j in range(5):heads+=r.randrange(2)
    if heads==2:hits+=1
print(f'Опыт {hits/a.trials:.4f}, теория {comb(5,2)/32:.4f}')
