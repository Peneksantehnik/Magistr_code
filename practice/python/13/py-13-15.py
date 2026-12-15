games = 0
streak = 0
while streak < 2:
    games += 1
    if int(input()):
        streak += 1
    else:
        streak = 0
print(games)
