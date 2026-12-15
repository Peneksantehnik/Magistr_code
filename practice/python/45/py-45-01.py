values = [int(x) for x in input().split() if x != 'NA']
print(sum(values) / len(values) if values else 'нет данных')
