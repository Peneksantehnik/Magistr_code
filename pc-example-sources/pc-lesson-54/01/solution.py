light = 0
standard = 0
heavy = 0
maximum = 0
for index in range(1, 6):
    mass = int(input(f"Масса коробки {index}, кг: "))
    if mass <= 2:
        light += 1
        print("лёгкая")
    elif mass <= 5:
        standard += 1
        print("обычная")
    else:
        heavy += 1
        print("тяжёлая")
    if mass > maximum:
        maximum = mass
print(f"Лёгких: {light}; обычных: {standard}; тяжёлых: {heavy}")
print(f"Самая тяжёлая: {maximum} кг")
