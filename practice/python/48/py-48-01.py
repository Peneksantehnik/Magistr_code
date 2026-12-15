class Product:

    def __init__(self, price, count):
        self.price = price
        self.count = count

    def total(self):
        return self.price * self.count
print(Product(int(input()), int(input())).total())
