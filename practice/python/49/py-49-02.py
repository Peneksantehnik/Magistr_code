class Rect:

    def __init__(self, w, h):
        self.w = w
        self.h = h

    def area(self):
        return self.w * self.h

class Square(Rect):

    def __init__(self, a):
        super().__init__(a, a)
figures = [Square(int(input())), Rect(int(input()), int(input()))]
print(sum((f.area() for f in figures)))
