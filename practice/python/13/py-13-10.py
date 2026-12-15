money = int(input())
price = int(input())
count = 0
while price <= money:
    money -= price
    count += 1
    price = int(input())
print(count, money)
