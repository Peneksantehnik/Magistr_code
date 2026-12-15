# 48. Классы — взаимодействие объектов · Практические задания

Реализуй указанный интерфейс в Python. Для каждого задания проверь несколько последовательностей вызовов. Примеры ниже — проверяемые контракты; они не являются реализацией.

## 48.01. Передача заряда

Два объекта Battery(capacity,charge), 0<=charge<=capacity. transfer(other,n) передаёт не более n, остатка отправителя и свободного места получателя. n>=0; передача самому себе возвращает 0. Возвращай фактически переданное количество.

**Пример проверки:**

```python
a=Battery(20,15); b=Battery(10,8)
assert a.transfer(b,9)==2 and (a.charge,b.charge)==(13,10)
assert a.transfer(b,4)==0 and a.transfer(a,3)==0
assert b.transfer(a,20)==7 and (a.charge,b.charge)==(20,3)
```

## 48.02. Комната звукозаписи

Класс Microphone(name) с флагом active=False. Класс Mixer хранит подключённые микрофоны; connect(mic) не допускает повторного подключения того же объекта, active_names() возвращает названия включённых в порядке подключения. Изменение микрофона сразу отражается в микшере.

**Пример проверки:**

```python
a=Microphone('A'); b=Microphone('B'); m=Mixer()
assert m.connect(a) and not m.connect(a) and m.connect(b)
assert m.active_names()==[]
b.toggle(); assert m.active_names()==['B']
a.toggle(); assert m.active_names()==['A','B']
```

## 48.03. Касса школьной ярмарки

Product(name,price,stock), целые цены и остатки >=0. Basket.buy(product,n) при n>0 и достаточном остатке уменьшает stock и добавляет стоимость в total. Иначе ничего не меняет. Две корзины работают с одним товаром.

**Пример проверки:**

```python
p=Product('Значок',40,3); a=Basket(); b=Basket()
assert a.buy(p,2) and a.total==80 and p.stock==1
assert not b.buy(p,2) and b.total==0 and p.stock==1
assert b.buy(p,1) and p.stock==0 and b.total==40
assert not a.buy(p,-1)
```

## 48.04. Прокат защитных чехлов

Case(size) хранит флаг rented. Shelf содержит объекты чехлов. rent(size) выдаёт первый свободный чехол нужного размера или None; give_back(case) принимает только принадлежащий полке выданный чехол. Размеры — строки.

**Пример проверки:**

```python
a=Case('M'); b=Case('M'); s=Shelf([a,b])
assert s.rent('M') is a and s.rent('M') is b and s.rent('M') is None
assert not s.give_back(Case('M')) and s.give_back(a) and not s.give_back(a)
assert s.rent('M') is a and s.rent('L') is None
```

## 48.05. Станция наблюдений

Reading(place,value) представляет измерение. Station.add(reading) добавляет объект; average(place) возвращает среднее по месту либо None. Изменение исходного объекта после добавления не должно менять запись — храни копию измерения.

**Пример проверки:**

```python
s=Station(); r=Reading('A',8); s.add(r); r.value=99
s.add(Reading('A',12)); s.add(Reading('B',3))
assert s.average('A')==10 and s.average('B')==3 and s.average('C') is None
```

## 48.06. Маршрут экскурсии

Stop(name,minutes) — остановка с неотрицательной длительностью. Route хранит остановки; insert(index,stop) допускает индекс от 0 до длины включительно; remove(index) возвращает удалённый объект или None; duration() возвращает суммарное время. Не допускай отрицательных индексов.

**Пример проверки:**

```python
r=Route(); a=Stop('Музей',20); b=Stop('Парк',15)
assert not r.insert(1,a) and r.insert(0,a) and r.insert(0,b)
assert r.duration()==35 and r.stops[0] is b
assert r.remove(-1) is None and r.remove(1) is a and r.duration()==15
```

## 48.07. Проверка комплекта оборудования

Item(name,working). Kit(required) хранит множество обязательных названий. add(item) добавляет объект, а missing() возвращает отсортированный список обязательных названий, для которых нет ни одного исправного предмета. Наличие сломанного дубликата не отменяет исправный.

**Пример проверки:**

```python
k=Kit(['кабель','камера']); c=Item('камера',False)
k.add(c); k.add(Item('кабель',True)); assert k.missing()==['камера']
k.add(Item('камера',True)); assert k.missing()==[]
assert Kit([]).missing()==[]
```

## 48.08. Оценка готовности выпуска

Segment(name,approved=False), Release содержит сегменты. approve(name) отмечает все сегменты с таким именем, возвращает число изменённых. ready() True только для непустого выпуска, где всё одобрено; progress() процент одобренных (0 для пустого).

**Пример проверки:**

```python
a=Segment('intro'); b=Segment('outro'); r=Release([a,b])
assert r.approve('intro')==1 and r.progress()==50 and not r.ready()
assert r.approve('intro')==0 and r.approve('missing')==0
assert r.approve('outro')==1 and r.ready() and b.approved
assert not Release([]).ready()
```

