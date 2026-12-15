from random import Random
rng = Random(42)
inside = 0
for trial in range(1, 10001):
    x = rng.random()
    y = rng.random()
    if x*x+y*y <= 1:
        inside += 1
    if trial == 100 or trial == 1000 or trial == 10000:
        print(f'{trial}: {4*inside/trial:.4f}')
assert inside == 7815
