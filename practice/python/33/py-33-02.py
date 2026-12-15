a = list(map(int, input().split()))
b = list(map(int, input().split()))
i = j = 0
out = []
while i < len(a) or j < len(b):
    if j == len(b) or (i < len(a) and a[i] <= b[j]):
        x = a[i]
        i += 1
    else:
        x = b[j]
        j += 1
    if not out or out[-1] != x:
        out.append(x)
print(*out)
