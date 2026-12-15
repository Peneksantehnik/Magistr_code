q = input().split()
k = int(input()) % len(q)
print(*q[-k:] + q[:-k])
