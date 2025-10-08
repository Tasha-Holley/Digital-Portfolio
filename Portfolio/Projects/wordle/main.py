import turtle as trtl

wn = trtl.Screen()


board = trtl.Turtle()
wordle = trtl.Turtle()


board.speed(1000)
board.hideturtle()
x = 50

wordle.penup()
wordle.hideturtle()
wordle.goto(-130, 100)
wordle.color("dark green")
wordle.write("Wordle", font=("Courier", 50, "bold"))

def ze_lines():
  for step in range(2):
    board.forward(x)
    board.right(90)
    board.forward(x*5)
    board.left(90)
    board.forward(x)
    board.left(90)
    board.forward(x*5)
    board.right(90)

def draw_board():
  board.penup()
  board.goto(-210,100)
  board.pendown()
  board.pensize(5)
  
  for step in range(4):
    board.forward(x*5)
    board.right(90)

  ze_lines()
  board.forward(x)
  board.right(90)
  ze_lines()
  
  

draw_board()
import Words
wn.listen()
wn.mainloop()