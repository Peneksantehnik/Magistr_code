import turtle
t = turtle.Turtle()
t.speed(0)

def key_r():
    t.color('red')
turtle.onkey(key_r, 'r')

def key_b():
    t.color('blue')
turtle.onkey(key_b, 'b')

def click(x, y):
    t.goto(x, y)
turtle.onscreenclick(click)
turtle.listen()
turtle.done()
