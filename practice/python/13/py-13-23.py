n = int(input())
k = 0
while n >= 10:
    s = 0
    while n:
        s += n % 10
        n //= 10
    n = s
    k += 1
print(n, k)
