n = input().count('<picture>')
limit = int(input())
size = max(n - 1, 0) * 120
print(size, max(size - limit, 0))
