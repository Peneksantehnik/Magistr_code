import math
import turtle
t = turtle.Turtle()
t.speed(0)

def click(x, y):
    r = math.sqrt(x * x + y * y)
    if r > 0:
        t.penup()
        t.goto(0, -r)
        t.pendown()
        t.circle(r)
turtle.onscreenclick(click)

def erase():
    t.clear()
turtle.onkey(erase, 'c')
turtle.listen()
turtle.done()
