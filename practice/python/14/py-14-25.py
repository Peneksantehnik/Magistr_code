def buy(money, price):
    if price > money:
        return money
    return money - price
balance = int(input())
count = 0
for i in range(int(input())):
    new = buy(balance, int(input()))
    if new != balance:
        count += 1
    balance = new
print(count, balance)
