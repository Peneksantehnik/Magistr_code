import turtle
t = turtle.Turtle()
t.speed(0)

def click(x, y):
    t.goto(x, y)
turtle.onscreenclick(click)

def home():
    t.penup()
    t.goto(0, 0)
    t.pendown()
turtle.onkey(home, 'h')

def erase():
    t.clear()
turtle.onkey(erase, 'c')
turtle.listen()
turtle.done()
