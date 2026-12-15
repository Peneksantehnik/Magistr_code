floor=int(input())
positions=[int(x) for x in input().split()]
choice=None
for i,pos in enumerate(positions,1):
    candidate=(abs(floor-pos),i)
    if choice is None or candidate<choice:choice=candidate
if choice is None:print('Нет свободных лифтов')
else:print(choice[1],choice[0])
