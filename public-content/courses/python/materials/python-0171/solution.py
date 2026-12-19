def signal(number):
    if number % 3 == 0 and number % 5 == 0:
        return "белый"
    if number % 3 == 0:
        return "синий"
    if number % 5 == 0:
        return "зелёный"
    return "нет"

cases = [(15, "белый"), (9, "синий"), (10, "зелёный"), (7, "нет"),
         (30, "белый"), (1, "нет")]
for value, expected in cases:
    assert signal(value) == expected
print("6 из 6. Роботы получили правильные сигналы.")
