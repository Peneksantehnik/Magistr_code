import turtle
t = turtle.Turtle()
t.speed(0)

def click(x, y):
    t.penup()
    t.goto(x, y - 6)
    t.pendown()
    t.begin_fill()
    t.circle(6)
    t.end_fill()
turtle.onscreenclick(click)
turtle.listen()
turtle.done()
