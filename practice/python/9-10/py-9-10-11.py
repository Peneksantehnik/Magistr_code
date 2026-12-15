gold = int(input())
order = int(input())
sold = min(order, gold // 3)
print('Яблок', sold, 'сдача', gold - 3 * sold)
