import math
n = int(input())
prime = n > 1
for i in range(2, int(math.sqrt(n)) + 1):
    if n % i == 0:
        prime = False
        break
if prime:
    print('да')
else:
    print('нет')
