n = int(input())
a = [list(map(int, input().split())) for i in range(n)]
print(sum((a[i][j] for i in range(n) for j in range(n) if i == j or i + j == n - 1)))
