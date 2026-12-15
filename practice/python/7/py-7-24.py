s = int(input())
d = 0
if s >= 3000:
    d = s * 15 // 100
elif s >= 1000:
    d = s * 5 // 100
print(s - d, d)
