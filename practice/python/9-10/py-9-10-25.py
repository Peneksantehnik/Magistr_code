key = input() == 'лес'
stone = not key
if input() == 'обмен':
    key = stone
    stone = False
end = input()
if end == 'замок' and key:
    print('победа')
elif end == 'рынок' and stone:
    print('богатство')
else:
    print('возвращение')
