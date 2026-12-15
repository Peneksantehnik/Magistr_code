e = int(input())
k = int(input())
row = (int(input()) - 1) // k
print(row // e + 1, row % e + 1)
