import turtle
t = turtle.Turtle()
t.speed(0)

def key_t():
    for i in range(3):
        t.forward(50)
        t.left(120)
turtle.onkey(key_t, 't')

def click(x, y):
    t.penup()
    t.goto(x, y)
    t.pendown()
turtle.onscreenclick(click)
turtle.listen()
turtle.done()
