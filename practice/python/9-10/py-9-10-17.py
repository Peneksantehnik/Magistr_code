g = int(input())
r = int(input())
price = 12 - r
if r >= 8:
    price = 0
if g >= price:
    print('союз', g - price)
else:
    print('отказ', g)
