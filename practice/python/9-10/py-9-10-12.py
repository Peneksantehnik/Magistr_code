weather = input()
action = input()
if weather == 'дождь' and action == 'огонь':
    print('погас')
elif weather == 'ветер' and action == 'парус':
    print('ускорение')
else:
    print('без перемен')
