import turtle
t = turtle.Turtle()
t.speed(0)

def lift():
    t.penup()
turtle.onkey(lift, 'u')

def lower():
    t.pendown()
turtle.onkey(lower, 'd')

def click(x, y):
    t.goto(x, y)
turtle.onscreenclick(click)
turtle.listen()
turtle.done()
