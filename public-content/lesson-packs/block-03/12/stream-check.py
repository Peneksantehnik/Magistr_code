n = int(input())
low = 0
high = 0
total = 0
good = 0
medium = 0
bad = 0
streak = 0
worst = 0
chart = ""
for i in range(n):
    value = int(input())
    if i == 0:
        low = value
        high = value
    low = min(low, value)
    high = max(high, value)
    total += value
    if value <= 100:
        good += 1
        chart += "G"
        streak = 0
    elif value <= 200:
        medium += 1
        chart += "M"
        streak = 0
    else:
        bad += 1
        chart += "B"
        streak += 1
        worst = max(worst, streak)
print("Шкала:", chart)
print("Мин/макс/среднее:", low, high, total / n)
print("G/M/B:", good, medium, bad)
print("Серия B:", worst)
