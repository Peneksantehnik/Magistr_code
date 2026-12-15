s = input()
k = int(input())
d = s.count('<td>') - s.count('<tr>') * k
if d == 0:
    print('ровно')
elif d > 0:
    print('лишних', d)
else:
    print('не хватает', -d)
