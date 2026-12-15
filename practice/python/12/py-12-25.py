first = -1
second = -1
for i in range(int(input())):
    x = int(input())
    if x > first:
        second = first
        first = x
    elif second < x < first:
        second = x
print(second)
