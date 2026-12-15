h = int(input())
a = int(input())
b = int(input())
day = 1
pos = a
while pos < h:
    pos += a - b
    day += 1
print(day)
