import turtle
t = turtle.Turtle()
t.speed(0)

def click(x, y):
    t.penup()
    t.goto(x, y - 8)
    t.pendown()
    t.circle(8)
    t.penup()
    t.goto(-x, y - 8)
    t.pendown()
    t.circle(8)
turtle.onscreenclick(click)
turtle.listen()
turtle.done()
