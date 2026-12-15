import argparse
from random import Random
p=argparse.ArgumentParser();p.add_argument('--n',type=int,default=3000);p.add_argument('--seed',type=int,default=19);a=p.parse_args()
if not 0<a.n<=100000:p.error('Допустимо 1–100000')
rng=Random(a.seed);keep=switch=0
for _ in range(a.n):
    prize=rng.randrange(3);guess=rng.randrange(3)
    opened=rng.choice([door for door in range(3) if door not in [prize,guess]])
    new=next(door for door in range(3) if door not in [guess,opened])
    keep+=guess==prize;switch+=new==prize
assert keep+switch==a.n
print('Всего:',keep+switch,'остались:',keep,'сменили:',switch)
