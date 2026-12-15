import turtle
t = turtle.Turtle()
t.speed(0)
for i in range(1, 4):
    t.penup()
    t.goto(0, -20 * i)
    t.pendown()
    t.circle(20 * i)
turtle.done()
