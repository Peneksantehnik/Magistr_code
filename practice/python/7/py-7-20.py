w = int(input())
h = int(input())
if w * 9 == 16 * h:
    print('16:9')
elif 3 * w == 4 * h:
    print('4:3')
elif w == h:
    print('1:1')
else:
    print('другой')
