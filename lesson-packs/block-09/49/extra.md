# 49. ООП · Дополнительные задания

Реализуй указанный интерфейс в Python. Для каждого задания проверь несколько последовательностей вызовов. Примеры ниже — проверяемые контракты; они не являются реализацией.

**Уровень:** для сильных учеников.

## 49.09. Очередь сообщений с независимым форматом

Message(text).format() возвращает текст. TimedMessage(text,minute) возвращает «N: текст», PriorityMessage(text,level) — «[N] текст». Outbox.add(msg) сохраняет объект; flush(limit) выводит первые limit форматированных сообщений и удаляет только их. limit>=0, порядок FIFO. Не используй ветвление по типу.

**Пример проверки:**

```python
o=Outbox(); o.add(TimedMessage('A',3)); o.add(PriorityMessage('B',2)); o.add(Message('C'))
assert o.flush(0)==[] and o.flush(2)==['3: A','[2] B']
assert o.flush(99)==['C'] and o.flush(1)==[]
```

## 49.10. Система жетонов с разными ограничениями

Wallet(balance>=0) имеет spend(n): списывает положительное целое n при достаточном остатке. DailyWallet(balance,limit) наследует Wallet и дополнительно ограничивает суммарные расходы дня; new_day() сбрасывает только дневной счётчик. При отказе никакое состояние не меняется.

**Пример проверки:**

```python
w=DailyWallet(20,5); assert w.spend(4) and not w.spend(2)
assert w.balance()==16 and w.used==4 and not w.spend(-1)
w.new_day(); assert w.spend(5) and w.balance()==11 and w.used==5
assert not w.spend('2') and Wallet(2).spend(2)
```

## 49.11. Разнородные задания учебного марафона

Challenge(name) определяет score(answer). ExactChallenge(name,expected) даёт 2 балла за точное совпадение, RangeChallenge(name,low,high) — 1 балл за целое число в диапазоне, иначе 0 (в том числе ошибочный текст). Marathon хранит задания и считает баллы по списку ответов одинаковой длины, возвращает None при несовпадении длины.

**Пример проверки:**

```python
m=Marathon([ExactChallenge('цвет','синий'),RangeChallenge('оценка',3,5)])
assert m.score(['синий','5'])==3 and m.score(['синий','x'])==2
assert m.score(['красный','6'])==0 and m.score([]) is None
assert Marathon([]).score([])==0
```

## 49.12. Политика допуска к виртуальному экспорту

Export(name,size) хранит размер МБ, size>=0. Policy.allowed(export) возвращает True. SizePolicy(limit) допускает только size<=limit; NamePolicy(prefix) допускает имена с указанным префиксом. AllPolicies хранит несколько объектов правил и сама реализует allowed: все правила должны пройти; пустой набор допускает всё. ExportQueue принимает политику, add(export) помещает только разрешённые объекты. Никаких проверок конкретных типов правил.

**Пример проверки:**

```python
q=ExportQueue(AllPolicies([NamePolicy('demo-'),SizePolicy(10)]))
assert not q.add(Export('demo-a',11)) and not q.add(Export('other',1))
assert q.add(Export('demo-b',10)) and len(q.jobs)==1
assert AllPolicies([]).allowed(Export('a',100))
```

