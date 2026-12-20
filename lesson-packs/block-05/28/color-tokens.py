# Цветные фишки — логическая головоломка
def show(board, moves):
    for item in board:
        print(item,end=' ')
    print()
    print('Ходов осталось:',10-moves)

def color_rank(color):
    if color == 'R':
        return 0
    if color == 'G':
        return 1
    return 2

def hint(board):
    for i in range(len(board)-1):
        if color_rank(board[i]) > color_rank(board[i+1]):
            return i+1
    return 0

start = ['B','R','G','B','R','G']
goal = ['R','R','G','G','B','B']
board = start[:]
moves = 0
print('Цветные фишки. Цель: R R G G B B')
while True:
    show(board,moves)
    print('1 Обмен | 2 Подсказка | 3 Перезапуск | 0 Выход')
    cmd = input('Команда: ')
    if cmd == '0':
        print('Работа завершена')
        break
    elif cmd == '3':
        board = start[:]
        moves = 0
        print('Перезапуск')
    elif cmd == '2':
        if board == goal or moves == 10:
            print('Раунд завершён')
        else:
            print('Обменяй позиции',hint(board),'и',hint(board)+1)
    elif cmd == '1':
        if board == goal or moves == 10:
            print('Раунд завершён')
            continue
        pos = input('Левая позиция 1–5: ')
        if len(pos)!=1 or pos not in '12345':
            print('Неверная позиция')
            continue
        i = int(pos)-1
        if board[i] == board[i+1]:
            print('Фишки одинаковы')
            continue
        temp = board[i]
        board[i] = board[i+1]
        board[i+1] = temp
        moves += 1
        if board == goal:
            print('Победа за',moves,'ходов')
        elif moves == 10:
            print('Ходы закончились')
    else:
        print('Неизвестная команда')
