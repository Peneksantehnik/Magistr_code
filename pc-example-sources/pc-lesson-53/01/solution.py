session = input("Название сеанса: ")
regular = int(input("Обычные билеты: "))
discount = int(input("Льготные билеты: "))
regular_sum = regular * 180
discount_sum = discount * 120
print(f"Сеанс: {session}")
print(f"Обычные ({regular} шт.): {regular_sum}")
print(f"Льготные ({discount} шт.): {discount_sum}")
print(f"Итог: {regular_sum + discount_sum}")
