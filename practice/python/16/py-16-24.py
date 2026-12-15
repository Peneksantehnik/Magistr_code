import turtle
t = turtle.Turtle()
t.speed(0)

def click(x, y):
    t.penup()
    t.goto(x, y)
    t.pendown()
    for a in range(-80, 81, 160):
        for b in range(-80, 81, 160):
            t.goto(a, b)
            t.goto(x, y)
turtle.onscreenclick(click)

def key_n():
    t.clear()
turtle.onkey(key_n, 'n')
turtle.listen()
turtle.done()
