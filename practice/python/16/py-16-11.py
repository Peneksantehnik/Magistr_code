import turtle
t = turtle.Turtle()
t.speed(0)

def forward():
    t.forward(30)
turtle.onkey(forward, 'Up')

def turn_left():
    t.left(90)
turtle.onkey(turn_left, 'Left')

def turn_right():
    t.right(90)
turtle.onkey(turn_right, 'Right')
turtle.listen()
turtle.done()
