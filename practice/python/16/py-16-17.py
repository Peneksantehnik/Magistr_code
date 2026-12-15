import turtle
t = turtle.Turtle()
t.speed(0)

def drag(x, y):
    t.goto(max(-100, min(x, 100)), max(-100, min(y, 100)))
t.ondrag(drag)

def erase():
    t.clear()
turtle.onkey(erase, 'c')
turtle.listen()
turtle.done()
