price = int(input())
paid = 0
while paid < price:
    coin = int(input())
    if coin == 0:
        break
    if coin == 1 or coin == 5 or coin == 10:
        paid += coin
    else:
        print('возврат')
if paid >= price:
    print('покупка', paid - price)
else:
    print('отмена', paid)
