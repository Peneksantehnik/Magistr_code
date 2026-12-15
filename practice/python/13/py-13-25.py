a = 0
b = 0
while max(a, b) < 5 or abs(a - b) < 2:
    if input() == 'A':
        a += 1
    else:
        b += 1
if a > b:
    print('A', a, b)
else:
    print('B', a, b)
