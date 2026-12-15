color = input()
blink = int(input())
if color == 'зелёный':
    if blink:
        print('ждать')
    else:
        print('идти')
else:
    print('стоп')
