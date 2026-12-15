s = 0
for i in range(1, int(input()) + 1):
    if i % 2:
        s += i
    else:
        s -= i
print(s)
