w = int(input())
h = int(input())
a = int(input())
b = int(input())
if min(w, h, a, b) <= 0:
    print("Ошибка: введите четыре положительных целых числа.")
else:
    # Считаем в целых пикселях: // округляет вниз без ошибки float.
    x = min(a, b * w // h)
    y = min(b, a * h // w)
    print("Обычный:", x, y, a * b - x * y)
    x = min(a, b * h // w)
    y = min(b, a * w // h)
    print("Поворот:", x, y, a * b - x * y)
