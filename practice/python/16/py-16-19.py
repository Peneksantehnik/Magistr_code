import turtle
t = turtle.Turtle()
t.speed(0)

def click(x, y):
    t.clear()
    t.penup()
    t.goto(0, 0)
    t.pendown()
    t.goto(x, y)
    print(x * x + y * y)
turtle.onscreenclick(click)
turtle.listen()
turtle.done()
