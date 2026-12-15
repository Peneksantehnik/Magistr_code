a = int(input())
b = int(input())
if a == b:
    print(0)
elif a == 1 and b == 2 or (a == 2 and b == 3) or (a == 3 and b == 1):
    print(1)
else:
    print(2)
