import turtle
t = turtle.Turtle()
t.speed(0)

def click(x, y):
    t.goto(x // 20 * 20, y // 20 * 20)
turtle.onscreenclick(click)
turtle.listen()
turtle.done()
