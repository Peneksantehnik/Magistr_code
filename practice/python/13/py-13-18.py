s = int(input())
goal = int(input())
add = int(input())
months = 0
while s < goal:
    s += s * 2 // 100 + add
    months += 1
print(months, s)
