t = (int(input()) + 9) // 10
n = int(input())
if input() == 'буря':
    t = t * 2
t = t + n
if t <= 12:
    print(t, 'успел')
else:
    print(t, 'поздно')
