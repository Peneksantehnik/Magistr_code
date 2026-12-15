def power(a, n):
    if n == 0:
        return 1
    half = power(a, n // 2)
    if n % 2:
        return half * half * a
    return half * half
print(power(int(input()), int(input())))
