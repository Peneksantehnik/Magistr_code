import turtle
t = turtle.Turtle()
t.speed(0)
for i in range(12):
    t.penup()
    t.forward(70)
    t.pendown()
    t.forward(10)
    t.penup()
    t.backward(80)
    t.left(30)
turtle.done()
