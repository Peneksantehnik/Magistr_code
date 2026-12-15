import turtle
t = turtle.Turtle()
t.speed(0)
t.pensize(8)

def click(x, y):
    t.penup()
    t.goto(x, 0)
    t.pendown()
    if y < 0:
        t.color('blue')
    else:
        t.color('green')
    t.goto(x, y)
turtle.onscreenclick(click)
turtle.listen()
turtle.done()
