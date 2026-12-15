a = int(input())
b = int(input())
t = int(input())
if a < b and a <= t < b or (a >= b and (t >= a or t < b)):
    print('да')
else:
    print('нет')
