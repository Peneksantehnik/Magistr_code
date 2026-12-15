n = int(input())
count = 0
for fives in range(n // 5 + 1):
    if (n - 5 * fives) % 2 == 0:
        count += 1
print(count)
