import turtle
t = turtle.Turtle()
t.speed(0)

def turn_left():
    t.left(45)
turtle.onkey(turn_left, 'Left')
turtle.listen()
turtle.done()
