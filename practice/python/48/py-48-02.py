class Box:

    def __init__(self, limit):
        self.limit = limit
        self.used = 0

    def add(self, n):
        take = min(self.limit - self.used, n)
        self.used += take
        return n - take
b = Box(int(input()))
print(b.add(int(input())), b.add(int(input())), b.used)
