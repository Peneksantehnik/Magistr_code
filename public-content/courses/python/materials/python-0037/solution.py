import sqlite3
def suitable(minimum):
    db = sqlite3.connect(':memory:')
    try:
        db.execute('CREATE TABLE rooms (name TEXT, seats INTEGER)')
        db.executemany('INSERT INTO rooms VALUES (?, ?)', [('Лаборатория',12),('Студия',6),('Мастерская',12)])
        return db.execute('SELECT name,seats FROM rooms WHERE seats >= ? ORDER BY seats DESC,name',(minimum,)).fetchall()
    finally:
        db.close()
assert suitable(10) == [('Лаборатория',12),('Мастерская',12)]
assert suitable(20) == []
for name,seats in suitable(10):
    print(name,seats)
