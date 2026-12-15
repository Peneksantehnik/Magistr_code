total = 0
k = 0
x = int(input())
while x != -1:
    total += x
    k += 1
    x = int(input())
if k:
    print(total / k)
else:
    print('нет оценок')
