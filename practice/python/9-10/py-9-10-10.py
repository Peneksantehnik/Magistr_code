safe = int(input())
box = input()
g = 0
hp = 10
if box == 'дуб':
    g = 8
elif box == 'ель':
    g = 3
    if not safe:
        hp = hp - 4
print(g, hp)
