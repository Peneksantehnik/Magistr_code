a = int(input())
b = int(input())
c = int(input())
if a and b and (not c) or (a and c and (not b)) or (b and c and (not a)):
    print('да')
else:
    print('нет')
