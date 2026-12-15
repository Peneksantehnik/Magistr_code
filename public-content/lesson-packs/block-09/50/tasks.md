# 50. Самостоятельные задания — ООП · Практические задания

Реализуй указанный интерфейс в Python. Для каждого задания проверь несколько последовательностей вызовов. Примеры ниже — проверяемые контракты; они не являются реализацией.

## 50.01. Очередь на фотозону

Спроектируй систему очереди. Создай класс Queue: join(name) добавляет непустое уникальное имя, serve() возвращает первого участника или None, leave(name) удаляет ожидающего. join и leave возвращают True/False. Выбери внутреннюю структуру самостоятельно.

**Пример проверки:**

```python
q=Queue(); assert q.serve() is None
assert q.join('А') and q.join('Б') and not q.join('А') and not q.join('')
assert q.leave('А') and not q.leave('А') and q.serve()=='Б'
```

## 50.02. Мастерская ремонта реквизита

Смоделируй заявки и мастерскую. Контракт: RepairDesk.add(code) создаёт заявку со статусом «новая», дубликат запрещён; advance(code) переводит «новая»→«в работе»→«готова», после чего ничего не меняет. status(code) возвращает строку или None. Операции add/advance возвращают True/False. Внутреннюю модель выбери самостоятельно.

**Пример проверки:**

```python
d=RepairDesk(); assert d.add('R1') and not d.add('R1') and d.add('R2')
assert d.advance('R1') and d.status('R1')=='в работе' and d.status('R2')=='новая'
assert d.advance('R1') and d.status('R1')=='готова' and not d.advance('R1')
assert d.status('R3') is None and not d.advance('R3')
```

## 50.03. Виртуальная оранжерея

Garden.add(name,water) регистрирует уникальное растение с влагой 0..10. day() уменьшает влагу всех растений на 2, не ниже 0. water(name,n) добавляет положительное целое количество до 10, возвращает False для неизвестного растения или n<=0, иначе True. dry() возвращает отсортированные имена с влагой <=2. add возвращает True/False.

**Пример проверки:**

```python
g=Garden(); assert g.add('мох',3) and g.add('алоэ',10) and not g.add('мох',4)
g.day(); assert g.dry()==['мох']
assert g.water('мох',99) and g.dry()==[] and not g.water('x',1)
for i in range(5): g.day()
assert g.dry()==['алоэ','мох'] and not g.water('мох',-1)
```

## 50.04. Автомат сигналов на учебном макете

Спроектируй модель двух направлений A и B. SignalBoard начинает с разрешения A; tick() переключает состояния A → STOP → B → STOP → A (и так далее). request() запоминает один запрос пешехода, даже если его повторяют. На ближайшем STOP запрос получает отдельный этап WALK после STOP, затем следующий автомобильный этап. signal() возвращает A/B/STOP/WALK; pending() показывает ожидающий запрос. На WALK новый запрос относится к следующему STOP. Это учебная модель, не контроллер реального транспорта.

**Пример проверки:**

```python
s=SignalBoard(); assert s.signal()=='A' and not s.pending()
s.request(); s.request(); assert s.pending()
s.tick(); assert s.signal()=='STOP'
s.tick(); assert s.signal()=='WALK' and not s.pending()
s.request(); s.tick(); assert s.signal()=='B' and s.pending()
s.tick(); assert s.signal()=='STOP'; s.tick(); assert s.signal()=='WALK'
s.tick(); assert s.signal()=='A'; s.tick(); s.tick(); assert s.signal()=='B'
assert SignalBoard().signal()=='A'
```

## 50.05. Редактор слоёв цифровой открытки

Спроектируй документ из независимых текстовых слоёв. Canvas.add(name,text) добавляет новый слой поверх остальных с уникальным непустым именем. toggle(name) меняет видимость; raise_layer(name) поднимает на один уровень, если слой не последний; remove(name) удаляет. Все операции возвращают True/False. render() возвращает текст самого верхнего видимого слоя или пустую строку. order() возвращает имена снизу вверх. Скрытый слой не меняет своего положения.

**Пример проверки:**

```python
c=Canvas(); assert c.render()==''
assert c.add('фон','синий') and c.add('надпись','Привет') and not c.add('фон','x')
assert c.render()=='Привет' and c.toggle('надпись') and c.render()=='синий'
assert c.raise_layer('фон') and c.order()==['надпись','фон']
assert c.toggle('надпись') and c.render()=='синий' and not c.raise_layer('фон')
assert c.remove('фон') and c.render()=='Привет' and not c.remove('фон')
assert c.toggle('надпись') and c.render()==''
```

## 50.06. Проверка цепочки переводов

Создай Ledger с несколькими виртуальными счетами. open(name,balance) создаёт новый счёт с целым неотрицательным балансом. transfer(a,b,n) передаёт целое положительное количество, не создавая деньги; неизвестные счета, самообмен и недостаток средств отклоняются. balance(name) возвращает число или None; total() — сумму. open/transfer возвращают True/False.

**Пример проверки:**

```python
l=Ledger(); assert l.open('A',10) and l.open('B',0) and not l.open('A',5)
assert l.transfer('A','B',7) and l.balance('A')==3 and l.balance('B')==7
assert not l.transfer('A','B',4) and not l.transfer('B','B',1) and not l.transfer('B','C',1)
assert l.total()==10 and l.balance('C') is None
```

## 50.07. Диспетчер съёмочных кадров

Система Board.add(code,priority) принимает уникальный код и целый приоритет. next() забирает код с максимальным приоритетом; при равенстве — более ранний добавленный. reprioritize(code,p) изменяет приоритет без изменения времени добавления. Методы add/reprioritize возвращают True/False; next при пустой очереди None.

**Пример проверки:**

```python
b=Board(); assert b.next() is None
assert b.add('A',1) and b.add('B',2) and b.add('C',2) and not b.add('A',3)
assert b.reprioritize('A',2) and b.next()=='A' and b.next()=='B'
assert not b.reprioritize('B',9) and b.next()=='C' and b.next() is None
```

## 50.08. Пульт виртуальных устройств

Спроектируй устройства Lamp и Fan с общим методом power() и toggle(). В выключенном состоянии потребление 0; включённые лампа и вентилятор расходуют 8 и 25 условных единиц. Panel.add(device) регистрирует объект один раз, total() считает текущее потребление, all_off() выключает все. add возвращает True/False.

**Пример проверки:**

```python
p=Panel(); l=Lamp(); f=Fan(); assert p.add(l) and p.add(f) and not p.add(l)
assert p.total()==0; l.toggle(); assert p.total()==8
f.toggle(); assert p.total()==33; p.all_off(); assert p.total()==0
assert not l.on and not f.on
```

