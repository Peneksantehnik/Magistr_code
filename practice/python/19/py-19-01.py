time = int(input())
for i in range(3):
    time -= int(input())
if time >= 0:
    print('запас', time)
else:
    print('не хватает', -time)
