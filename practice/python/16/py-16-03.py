import turtle
t = turtle.Turtle()
t.speed(0)
t.circle(40)

def erase():
    t.clear()
turtle.onkey(erase, 'c')
turtle.listen()
turtle.done()
