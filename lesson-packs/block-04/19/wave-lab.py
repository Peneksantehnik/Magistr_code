import turtle
import math
screen=turtle.Screen()
screen.setup(720,520)
screen.title('Лаборатория волн')
screen.bgcolor('#edf2f7')
screen.tracer(0)
pen=turtle.Turtle(visible=False)
pen.speed(0)
amp=60
period=120

def draw():
    pen.clear()
    pen.color('#aab7c6')
    pen.pensize(1)
    for x in range(-300,301,60):
        pen.penup();pen.goto(x,-140);pen.pendown();pen.goto(x,140)
    for y in range(-120,121,40):
        pen.penup();pen.goto(-300,y);pen.pendown();pen.goto(300,y)
    pen.color('#355d80');pen.pensize(3)
    pen.penup();pen.goto(-300,amp*math.sin(0));pen.pendown()
    for x in range(-300,301):
        pen.goto(x,amp*math.sin(2*math.pi*(x+300)/period))
    pen.penup();pen.goto(0,185);pen.color('#24344c')
    pen.write('ЛАБОРАТОРИЯ ВОЛН',align='center',font=('Arial',20,'bold'))
    pen.goto(0,-185)
    pen.write('Амплитуда: '+str(amp)+'   Период: '+str(period),align='center',font=('Arial',15,'normal'))
    pen.goto(0,-220)
    pen.write('↑ ↓ амплитуда   ← → период   R сброс',align='center',font=('Arial',12,'normal'))
    screen.update()

def up():
    global amp
    amp=min(120,amp+10);draw()
def down():
    global amp
    amp=max(0,amp-10);draw()
def shorter():
    global period
    period=max(40,period-20);draw()
def longer():
    global period
    period=min(300,period+20);draw()
def reset():
    global amp,period
    amp=60;period=120;draw()
screen.onkey(up,'Up')
screen.onkey(down,'Down')
screen.onkey(shorter,'Left')
screen.onkey(longer,'Right')
screen.onkey(reset,'r')
screen.listen()
draw()
screen.mainloop()
