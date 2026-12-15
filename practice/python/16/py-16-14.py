import turtle
t = turtle.Turtle()
t.speed(0)

def click(x, y):
    if x < 0:
        t.color('blue')
    else:
        t.color('red')
    t.goto(x, y)
turtle.onscreenclick(click)
turtle.listen()
turtle.done()
