import turtle
t = turtle.Turtle()
t.speed(0)

def click(x, y):
    for i in range(5):
        t.penup()
        t.goto(x * 2 * i / 10, y * 2 * i / 10)
        t.pendown()
        t.goto(x * (2 * i + 1) / 10, y * (2 * i + 1) / 10)
turtle.onscreenclick(click)
turtle.listen()
turtle.done()
