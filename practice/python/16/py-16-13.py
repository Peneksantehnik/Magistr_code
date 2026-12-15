import turtle
t = turtle.Turtle()
t.speed(0)

def key_1():
    t.pensize(2)
turtle.onkey(key_1, '1')

def key_2():
    t.pensize(9)
turtle.onkey(key_2, '2')

def drag(x, y):
    t.goto(x, y)
t.ondrag(drag)

def erase():
    t.clear()
turtle.onkey(erase, 'c')
turtle.listen()
turtle.done()
