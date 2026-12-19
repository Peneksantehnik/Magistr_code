dictionary=0
valid=1
print("Обсерватория Европы. Неизвестный сигнал повторяется.")
print("1 — изучить сигнал; 2 — отправить приветствие")
a=input()
if a=="1":
    dictionary=1
    print("Словарь: ЛУМ — обмен, ТАР — уход, НЕК — неисправность.")
elif a=="2":
    print("В ответ слышны три неизвестных слова.")
else:
    valid=0
if valid:
    print("Ответ: 1 — ЛУМ; 2 — ТАР; 3 — НЕК")
    b=input()
    if b=="1":
        print("На карте появился символ встречи.")
    elif b=="2":
        print("Сигнал исчезает.")
    elif b=="3":
        print("Сигнал переходит в редкие импульсы.")
    else:
        valid=0
if valid:
    print("1 — координаты маяка; 2 — координаты станции")
    c=input()
    if c!="1" and c!="2":
        valid=0
if not valid:
    print("Ошибка выбора")
elif b=="2":
    print("Тишина")
elif b=="3":
    print("Отложенный контакт")
elif c=="1":
    print("Первый контакт")
elif dictionary:
    print("Прямой обмен")
else:
    print("Непроверенный контакт")
