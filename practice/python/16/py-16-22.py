import turtle
t = turtle.Turtle()
t.speed(0)

def stamp():
    for i in range(4):
        t.forward(35)
        t.left(90)
turtle.onkey(stamp, 'space')

def turn_right():
    t.right(15)
turtle.onkey(turn_right, 'Right')

def turn_left():
    t.left(15)
turtle.onkey(turn_left, 'Left')
turtle.listen()
turtle.done()
