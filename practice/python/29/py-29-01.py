scores = list(map(int, input().split()))
print(*sorted(scores, reverse=True)[:3])
