n = abs(int(input()))
digits = 1
while n >= 10:
    digits += 1
    n //= 10
print(digits)
