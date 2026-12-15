# 47. Классы — состояние объекта · Дополнительные задания

Реализуй указанный интерфейс в Python. Для каждого задания проверь несколько последовательностей вызовов. Примеры ниже — проверяемые контракты; они не являются реализацией.

**Уровень:** для сильных учеников.

## 47.09. Редактор с отменой и повтором

Класс Draft(text). replace(text) сохраняет предыдущую версию, undo() откатывает, redo() возвращает отменённую версию. Новое редактирование после undo очищает возможность redo. Методы undo/redo возвращают False при отсутствии истории, True при успехе.

**Пример проверки:**

```python
a=Draft('A'); b=Draft('B')
a.replace('C'); a.replace('D'); assert a.undo() and a.text=='C'
assert a.undo() and a.text=='A' and not a.undo()
assert a.redo() and a.text=='C'; a.replace('E'); assert not a.redo()
assert b.text=='B' and not b.undo()
```

## 47.10. Кредит времени рендер-станции

Класс RenderCredit(limit) хранит остаток целых минут. start(n) резервирует положительное n, если нет активного задания и достаточно кредита. advance(n) уменьшает активный остаток на min(n, остаток); cancel() возвращает неиспользованные зарезервированные минуты. Все n целые неотрицательные; start(0) отклоняется.

**Пример проверки:**

```python
r=RenderCredit(20); assert r.start(12) and r.credit==8
assert not r.start(1); r.advance(5); r.cancel(); assert r.credit==15
assert not r.start(16) and not r.start(0) and r.start(15)
r.advance(99); r.cancel(); assert r.credit==0
```

## 47.11. Калибровка датчика

Класс Sensor(window), window>=1. add(value) сохраняет только последние window числовых измерений; baseline() возвращает медиану окна, для пустого окна None; deviation(value) возвращает разность с медианой или None. Не сортируй исходную историю на месте.

**Пример проверки:**

```python
s=Sensor(3); assert s.baseline() is None and s.deviation(4) is None
s.add(8); s.add(2); assert s.baseline()==5
s.add(9); s.add(3); assert s.values==[2,9,3] and s.deviation(8)==5
assert s.values==[2,9,3]
```

## 47.12. Плейлист с историей переходов

Класс Player(tracks) получает непустой список уникальных названий. next() перемещает к следующему треку по кругу, jump(index) к допустимому индексу, back() возвращает предыдущую позицию из истории. Неудачный jump не меняет историю. current() возвращает название. Изменения внешнего списка после создания не должны влиять на объект.

**Пример проверки:**

```python
tracks=['A','B','C']; p=Player(tracks); tracks.clear()
p.next(); assert p.current()=='B'; assert p.jump(2); p.next(); assert p.current()=='A'
assert not p.jump(-1) and p.back() and p.current()=='C'
assert p.back() and p.current()=='B' and p.back() and p.current()=='A' and not p.back()
```

