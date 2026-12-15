s = int(input())
count = 0
for i in range(1, 7):
    for j in range(1, 7):
        if i + j == s:
            count += 1
print(count)
