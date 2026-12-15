def digit_total(n):
    total = 0
    while n:
        total += n % 10
        n //= 10
    return total
n = int(input())
print(digit_total(n // 1000) == digit_total(n % 1000))
