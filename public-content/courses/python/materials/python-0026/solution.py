from csv import DictReader
from io import StringIO

def summary(source):
    total = count = bad = 0
    for row in DictReader(source):
        try:
            score = int(row['score'])
        except (ValueError, TypeError):
            bad += 1
            continue
        if not 0 <= score <= 10:
            bad += 1
            continue
        total += score
        count += 1
    return count, bad, total / count if count else None

result = summary(StringIO('task,score\nA,8\nB,10\nC,0\nD,нет\n'))
assert result == (3, 1, 6.0)
assert summary(StringIO('task,score\n')) == (0, 0, None)
print(*result)
