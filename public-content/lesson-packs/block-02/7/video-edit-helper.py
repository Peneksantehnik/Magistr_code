a=int(input())
b=int(input())
f=int(input())
if a>b:
    print("Удалить",a-b)
elif a<b:
    print("Добавить",b-a)
else:
    print("Длительность подходит")
if f==1:
    print("1080x1920")
elif f==2:
    print("1920x1080")
elif f==3:
    print("1080x1080")
else:
    print("Ошибка формата")
