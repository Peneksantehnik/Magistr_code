import turtle
t = turtle.Turtle()
t.speed(0)

def click(x, y):
    print(x, y)
turtle.onscreenclick(click)
turtle.listen()
turtle.done()
