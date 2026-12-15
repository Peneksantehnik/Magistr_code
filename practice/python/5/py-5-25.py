import turtle
t = turtle.Turtle()
t.speed(0)
for i in range(8):
    side = 20 + i * 8
    t.forward(side)
    t.left(90)
    t.forward(side)
    t.left(90)
    t.forward(side)
    t.left(90)
    t.forward(side)
    t.left(90)
    t.left(15)
turtle.done()
