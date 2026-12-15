import turtle
t = turtle.Turtle()
t.speed(0)

def stamp():
    t.forward(25)
turtle.onkey(stamp, 'space')
turtle.listen()
turtle.done()
