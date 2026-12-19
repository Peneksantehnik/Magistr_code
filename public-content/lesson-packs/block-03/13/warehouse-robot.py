position = 0
energy = 8
turns = 0
quit_game = False
while position != 5 and (energy > 0 or position == 0) and turns < 15 and not quit_game:
    command = input()
    turns += 1
    if command == "quit":
        quit_game = True
    elif command == "r" and energy > 0 and position < 5:
        position += 1
        energy -= 1
    elif command == "l" and energy > 0 and position > 0:
        position -= 1
        energy -= 1
    elif command == "charge" and position == 0:
        energy = 8
    print(position, energy)
if position == 5:
    print("Доставлено")
elif quit_game:
    print("Отмена")
else:
    print("Не доставлено")
