best_price = 0
best_cash = -1
for price in range(3, 9):
    stock = 8
    cash = 0
    for day in range(3):
        sold = min(stock, max(0, 8-price))
        stock -= sold
        cash += sold * price
    print(price, cash, stock)
    if cash > best_cash:
        best_cash = cash
        best_price = price
print('Лучшая цена:', best_price)
