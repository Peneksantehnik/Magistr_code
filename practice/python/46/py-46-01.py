board = input() + input() + input()
print(' '.join((str(i + 1) for i, x in enumerate(board) if x == '.')) or 'нет')
