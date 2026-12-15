# 49. ООП · Практические задания

Реализуй указанный интерфейс в Python. Для каждого задания проверь несколько последовательностей вызовов. Примеры ниже — проверяемые контракты; они не являются реализацией.

## 49.01. Защищённый счётчик ресурсов

Класс Quota(limit>=0) хранит остаток в _left. Метод remaining() возвращает его; consume(n) разрешает только положительные целые n в пределах остатка. Не меняй _left из внешнего кода. Отклонённая операция возвращает False.

**Пример проверки:**

```python
q=Quota(5); assert q.consume(3) and q.remaining()==2
assert not q.consume(-1) and not q.consume(3) and not q.consume(1.5)
assert q.consume(2) and q.remaining()==0
```

## 49.02. Разные способы доставки макета

Класс Delivery(base) с cost(weight) = base + 10*weight. Express наследует Delivery и переопределяет cost: добавляет 50 к стоимости родителя. weight и base — неотрицательные целые. Проверь одинаковый вызов для обоих классов.

**Пример проверки:**

```python
assert Delivery(20).cost(3)==50 and Express(20).cost(3)==100
assert Express(0).cost(0)==50 and isinstance(Express(0),Delivery)
```

## 49.03. Экспонаты с единым интерфейсом

Exhibit(name) возвращает name из label(). AudioExhibit(name,seconds) добавляет длительность в формате «название (N с)»; ModelExhibit(name,scale) добавляет « (1:N)». Используй наследование и один цикл вывода этикеток без проверок типов.

**Пример проверки:**

```python
assert labels([Exhibit('Фото'),AudioExhibit('Голос',12),ModelExhibit('Дом',50)])==['Фото','Голос (12 с)','Дом (1:50)']
assert labels([])==[]
```

## 49.04. Оповещения для панели событий

Создай TextNotice(text) с render() = text и WarningNotice, который возвращает «! » + text. Функция publish(notices) возвращает строки render(), соединённые переносом. Новый тип уведомлений должен подключаться без изменения publish.

**Пример проверки:**

```python
assert publish([TextNotice('Готово'),WarningNotice('Пауза')])=='Готово\n! Пауза'
assert publish([])==''
class QuietNotice:
    def render(self): return '...'
assert publish([QuietNotice()])=='...'
```

## 49.05. Независимые правила начисления баллов

Rule.points(n) возвращает n, DoubleRule возвращает 2*n, CapRule(cap) возвращает min(n,cap). Scoreboard принимает объект правила, add(n) прибавляет начисленные баллы. replace_rule(rule) влияет только на будущие начисления. n,cap>=0.

**Пример проверки:**

```python
s=Scoreboard(Rule()); s.add(5); s.replace_rule(DoubleRule()); s.add(3)
assert s.total==11
s.replace_rule(CapRule(2)); s.add(99); assert s.total==13
assert Scoreboard(DoubleRule()).total==0
```

## 49.06. Снимки настроек

Settings(values) хранит копию словаря строковых ключей и целых значений. set(key,value) меняет только существующие ключи, возвращает True/False. snapshot() возвращает независимую копию. Доступ к внутреннему словарю только через методы.

**Пример проверки:**

```python
v={'volume':10}; s=Settings(v); v['volume']=30
assert s.snapshot()=={'volume':10}
x=s.snapshot(); x['volume']=99
assert s.snapshot()=={'volume':10} and not s.set('x',1)
assert s.set('volume',20) and s.snapshot()=={'volume':20}
```

## 49.07. Преобразование процедурного расчёта проката

Исходный алгоритм: if kind=="hour": total=minutes//60*100+(100 if minutes%60 else 0); else: total=250. Перепиши как HourlyRental.cost(minutes) и FlatRental.cost(minutes), с общим предком Rental. При minutes=0 почасовой тариф 0, фиксированный 250. total_cost(rentals,minutes) складывает цены всех объектов. minutes>=0.

**Пример проверки:**

```python
assert HourlyRental().cost(0)==0 and HourlyRental().cost(60)==100
assert total_cost([HourlyRental(),FlatRental()],61)==450
assert total_cost([],5)==0
```

## 49.08. Редактирование изображений: порядок фильтров

Filter.apply(value) возвращает исходную яркость 0..255. Brighten(delta) прибавляет delta с ограничением 0..255; Invert меняет значение на 255-value. Pipeline принимает список фильтров, apply(value) последовательно применяет каждый. Порядок имеет значение.

**Пример проверки:**

```python
assert Pipeline([Brighten(30),Invert()]).apply(240)==0
assert Pipeline([Invert(),Brighten(30)]).apply(240)==45
assert Pipeline([]).apply(80)==80 and Brighten(-99).apply(20)==0
```

