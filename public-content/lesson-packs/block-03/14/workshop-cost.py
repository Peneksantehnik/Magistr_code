def base_cost(n):
    if n == 0:
        return 0
    return 40 + n * 12
def order_cost(n, urgent):
    base = base_cost(n)
    if urgent == 1:
        return base * 1.2
    return base
def show_quote(n, amount):
    print("Партия:", n, "Стоимость:", amount)
total = 0
n = int(input())
while n != -1:
    urgent = int(input())
    amount = order_cost(n, urgent)
    show_quote(n, amount)
    total += amount
    n = int(input())
print("Итого:", total)
