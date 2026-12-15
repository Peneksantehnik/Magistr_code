# 48. Классы — взаимодействие объектов · Дополнительные задания

Реализуй указанный интерфейс в Python. Для каждого задания проверь несколько последовательностей вызовов. Примеры ниже — проверяемые контракты; они не являются реализацией.

**Уровень:** для сильных учеников.

## 48.09. Распределение работы между принтерами

Job(name,pages), pages>0. Printer(name) хранит очередь объектов и workload(). Dispatcher отправляет задание на принтер с минимальной суммарной нагрузкой, при равенстве — первый по порядку. Повторно отправлять тот же объект нельзя. Для пустого набора принтеров возвращай None.

**Пример проверки:**

```python
a=Printer('A'); b=Printer('B'); d=Dispatcher([a,b]); j=Job('j',10)
assert d.send(j)=='A' and d.send(j) is None
assert d.send(Job('k',3))=='B' and d.send(Job('l',7))=='B'
assert d.send(Job('m',1))=='A' and a.workload()==11 and b.workload()==10
assert Dispatcher([]).send(j) is None
```

## 48.10. Резервирование ряда

Seat(number) с владельцем None. Row.reserve(owner,count) ищет первый непрерывный блок свободных мест длины count>0, резервирует атомарно и возвращает номера; при отсутствии возвращает []. cancel(owner) освобождает все места этого владельца, возвращает число. owner — непустая строка.

**Пример проверки:**

```python
r=Row(5); assert r.reserve('A',2)==[1,2] and r.reserve('B',2)==[3,4]
assert r.cancel('A')==2 and r.reserve('C',3)==[]
assert r.cancel('B')==2 and r.reserve('C',5)==[1,2,3,4,5]
assert r.reserve('D',0)==[] and Row(0).reserve('E',1)==[]
```

## 48.11. Обмен коллекционными карточками

Collector(name,cards) хранит список уникальных идентификаторов. trade(other,mine,theirs) атомарно обменивает карты, только если каждый владеет своей и не имеет получаемой. Самообмен запрещён, исходные списки копируются.

**Пример проверки:**

```python
a=Collector('A',['a','c']); b=Collector('B',['b','c'])
assert not a.trade(b,'a','c') and a.cards==['a','c']
assert a.trade(b,'a','b') and a.cards==['c','b'] and b.cards==['c','a']
assert not a.trade(a,'b','c') and not a.trade(b,'x','a')
```

## 48.12. Резервирование расходников набора

Material(name,stock), stock>=0. Workshop хранит уникальные по имени объекты. reserve(requirements) получает словарь имя: положительное количество, проверяет наличие всех материалов прежде, чем менять остатки; возвращает False при любой невозможности. Пустая заявка допустима.

**Пример проверки:**

```python
a=Material('бумага',10); b=Material('нить',2); w=Workshop([a,b])
assert not w.reserve({'бумага':3,'нить':3}) and a.stock==10 and b.stock==2
assert w.reserve({'бумага':3,'нить':2}) and (a.stock,b.stock)==(7,0)
assert not w.reserve({'x':1}) and not w.reserve({'бумага':0}) and w.reserve({})
```

