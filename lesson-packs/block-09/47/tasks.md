# 47. Классы — состояние объекта · Практические задания

Реализуй указанный интерфейс в Python. Для каждого задания проверь несколько последовательностей вызовов. Примеры ниже — проверяемые контракты; они не являются реализацией.

## 47.01. Электронный пропуск

Создай класс Pass(owner, limit). Метод enter() расходует одно посещение и возвращает True, если проход разрешён. При нуле возвращает False, не меняя состояние. Два пропуска должны быть независимы. limit — целое неотрицательное.

**Пример проверки:**

```python
a=Pass('Мира',1); b=Pass('Лев',2)
assert a.enter() and not a.enter()
assert a.left==0 and b.left==2
assert b.enter() and b.left==1
assert not Pass('Ноль',0).enter()
```

## 47.02. Регулятор громкости

Класс Speaker(volume): начальная громкость 0–100. change(delta) прибавляет целое delta, ограничивает результат диапазоном 0–100 и возвращает новую громкость.

**Пример проверки:**

```python
s=Speaker(90)
assert s.change(25)==100
assert s.change(-150)==0
assert s.change(12)==12
assert Speaker(5).volume==5
```

## 47.03. Карточка повторения

Класс Card(question, answer). Метод check(text) сравнивает ответ без учёта регистра и крайних пробелов, увеличивает attempts при любой попытке и correct при верной. accuracy() возвращает процент верных ответов (0 до попыток).

**Пример проверки:**

```python
c=Card('Столица Японии','Токио')
assert c.accuracy()==0
assert c.check(' ТОКИО ') and not c.check('Осака')
assert c.attempts==2 and c.accuracy()==50
assert not c.check('') and c.correct==1
```

## 47.04. Место на карте

Класс Cursor(x,y) хранит позицию в квадрате 0..9 по каждой оси. move(dx,dy) перемещает курсор только если обе новые координаты допустимы, иначе оставляет обе прежними. Возвращает True/False.

**Пример проверки:**

```python
c=Cursor(8,3)
assert not c.move(2,1) and (c.x,c.y)==(8,3)
assert c.move(1,-3) and (c.x,c.y)==(9,0)
assert not c.move(0,-1)
```

## 47.05. Планшет в режиме ожидания

Класс Tablet(charge) с зарядом 0–100, флагом awake (сначала False). wake() включает устройство только при положительном заряде; sleep() выключает; minute() расходует 2% только если awake, при разрядке выключает. charge не может стать отрицательным.

**Пример проверки:**

```python
t=Tablet(3); t.minute(); assert t.charge==3
t.wake(); t.minute(); assert t.charge==1 and t.awake
t.minute(); assert t.charge==0 and not t.awake
t.wake(); assert not t.awake
```

## 47.06. Трекер читаемой книги

Класс Book(title,pages), pages>0. read(n) продвигает закладку на n страниц (n>=0), не дальше конца. progress() возвращает процент. restart() возвращает закладку на начало.

**Пример проверки:**

```python
b=Book('Комикс',40); b.read(10); assert b.progress()==25
b.read(100); assert b.position==40 and b.progress()==100
b.restart(); assert b.progress()==0
```

## 47.07. Буфер записей звуковой дорожки

Класс AudioBuffer(capacity), capacity>=0. add(seconds) добавляет неотрицательную целую длительность, если хватает места; undo() отменяет последнюю запись, возвращает её длительность или 0 при пустом буфере; total() возвращает сумму. Отклонённая запись не попадает в историю.

**Пример проверки:**

```python
a=AudioBuffer(10); b=AudioBuffer(10)
assert a.add(7) and not a.add(4) and a.add(3)
assert a.total()==10 and a.undo()==3 and a.total()==7
assert b.total()==0 and b.undo()==0
```

## 47.08. Термостат учебного инкубатора

Класс Thermostat(target,current), целые значения. tick() меняет current на 1 в сторону target; set_target(value) устанавливает цель только от 15 до 30 включительно. Метод stable() сообщает, равны ли температуры. Это условная модель, не управление реальным устройством.

**Пример проверки:**

```python
t=Thermostat(20,19); t.tick(); assert t.stable()
t.tick(); assert t.current==20
assert not t.set_target(31) and t.set_target(15)
t.tick(); assert t.current==19 and not t.stable()
```

