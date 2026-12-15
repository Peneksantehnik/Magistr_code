import turtle
t = turtle.Turtle()
t.speed(0)
t.pensize(4)

def drag(x, y):
    t.goto(x, y)
t.ondrag(drag)
turtle.listen()
turtle.done()
