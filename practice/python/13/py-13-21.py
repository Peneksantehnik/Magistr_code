a = int(input())
b = int(input())
area = a * b
while b:
    r = a % b
    a = b
    b = r
print(a, area // (a * a))
