free=int(input())
size=int(input())
backup=int(input())
mode=input()
consent=int(input())
if free<size:
    print("Сохранение: нет")
    print("Публикация: нет")
else:
    print("Сохранение: да")
    if backup and (mode=="private" or (mode=="public" and consent)):
        print("Публикация: да")
    else:
        print("Публикация: нет")
