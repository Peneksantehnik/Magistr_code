run = 0
best = 0
for i in range(int(input())):
    if int(input()) == 1:
        run += 1
    else:
        run = 0
    best = max(best, run)
print(best)
