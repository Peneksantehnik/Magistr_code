def mirror(x):
    n = x
    r = 0
    while n:
        r = r * 10 + n % 10
        n //= 10
    return r == x
count = 0
for x in range(int(input()), int(input()) + 1):
    if mirror(x):
        count += 1
print(count)
