import turtle
t = turtle.Turtle()
t.speed(0)

def forward():
    t.forward(20)
turtle.onkey(forward, 'Up')

def backward():
    t.backward(20)
turtle.onkey(backward, 'Down')
turtle.listen()
turtle.done()
