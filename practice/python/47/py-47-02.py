class Counter:

    def __init__(self):
        self.value = 0

    def add(self):
        self.value += 1
a = Counter()
b = Counter()
for key in input():
    if key == 'A':
        a.add()
    else:
        b.add()
print(a.value, b.value)
