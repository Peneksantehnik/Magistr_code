a = int(input())
b = int(input())
h = int(input())
print(max(0, b - a), max(0, h - max(0, a - b)))
