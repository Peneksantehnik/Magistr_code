class Item:

    def __init__(self, price, count):
        self.cost = price * count

class Order:

    def __init__(self):
        self.items = []

    def total(self):
        return sum((i.cost for i in self.items))
order = Order()
for i in range(int(input())):
    order.items.append(Item(*map(int, input().split())))
print(order.total())
