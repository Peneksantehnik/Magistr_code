d = int(input()) - 8000
if d < 0:
    print('ещё', -d)
elif d == 0:
    print('точно')
else:
    print('сверх', d)
