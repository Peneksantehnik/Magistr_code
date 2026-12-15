def proper(n):
    total = 0
    for d in range(1, n):
        if n % d == 0:
            total += d
    return total
a = int(input())
b = int(input())
print(a != b and proper(a) == b and (proper(b) == a))
