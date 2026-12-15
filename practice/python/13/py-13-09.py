secret = int(input())
guess = int(input())
tries = 1
while guess != secret:
    if guess < secret:
        print('больше')
    else:
        print('меньше')
    guess = int(input())
    tries += 1
print('угадано', tries)
