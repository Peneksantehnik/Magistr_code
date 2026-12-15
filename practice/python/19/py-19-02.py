t = int(input())
n = int(input())
done = 0
for i in range(n):
    cost = int(input())
    if i == done and cost <= t:
        done += 1
        t -= cost
print(done, t)
