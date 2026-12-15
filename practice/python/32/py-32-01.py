n = int(input())
j = int(input()) - 1
matrix = [list(map(int, input().split())) for i in range(n)]
print(*(row[j] for row in matrix))
