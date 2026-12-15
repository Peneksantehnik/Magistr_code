import turtle
t = turtle.Turtle()
t.speed(0)

def click(x, y):
    if x * x + y * y <= 10000:
        t.goto(x, y)
        print('точно')
    else:
        print('мимо')
turtle.onscreenclick(click)
turtle.listen()
turtle.done()
