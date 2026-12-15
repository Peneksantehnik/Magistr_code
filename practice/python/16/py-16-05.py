import turtle
t = turtle.Turtle()
t.speed(0)

def click(x, y):
    t.goto(x, y)
turtle.onscreenclick(click)
turtle.listen()
turtle.done()
