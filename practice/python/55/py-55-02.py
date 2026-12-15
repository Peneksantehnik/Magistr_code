directions = [(1, 0), (0, 1), (-1, 0), (0, -1)]
d = x = y = 0
seen = {(0, 0)}
for c in input():
    if c == 'L':
        d = (d + 1) % 4
    elif c == 'R':
        d = (d - 1) % 4
    else:
        dx, dy = directions[d]
        x += dx
        y += dy
        seen.add((x, y))
print(x, y, len(seen))
