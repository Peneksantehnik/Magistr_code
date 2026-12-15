a = list(map(int, input().split()))
print(*(a[i] - a[i - 1] for i in range(1, len(a))))
