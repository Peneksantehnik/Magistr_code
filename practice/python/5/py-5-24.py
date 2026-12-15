import turtle
t = turtle.Turtle()
t.speed(0)
for i in range(10):
    t.forward(20 + 6 * i)
    t.backward(20 + 6 * i)
    t.left(36)
turtle.done()
