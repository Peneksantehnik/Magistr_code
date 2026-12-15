n = int(input())
field = [input() for i in range(n)]
r = c = 0
found = set()
moves = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}
for m in input():
    dr, dc = moves[m]
    y, x = (r + dr, c + dc)
    if 0 <= x < n and 0 <= y < n and (field[y][x] != '#'):
        r, c = (y, x)
        if field[r][c] == '*':
            found.add((r, c))
print(len(found))
