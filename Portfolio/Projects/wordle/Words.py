import turtle as trtl
import random as rand

r = 32
xpl = -200
ypl = 50
cx = xpl - 7
cy = ypl + 47

writer = trtl.Turtle()
color = trtl.Turtle()
wins = trtl.Turtle()
score = trtl.Turtle()
writer.hideturtle()
color.hideturtle()
color.penup()
color.goto(cx, cy)
color.speed(100)
writer.penup()
writer.goto(xpl, ypl)
score.hideturtle()
score.penup()
wins.hideturtle()
wins.penup()
wins.goto(60,80)

wins.write("Wins     Losses", font=("Arial", 15, "bold"))

#stackoverflow.com
words = open("list.txt").readlines()

def green():
  color.pen(fillcolor="light green", pencolor="black", pensize=10)
  color.begin_fill()
  color.right(135)
  color.circle(r, 360, 4)
  color.end_fill()
  color.left(135)


def yellow():
  color.pen(fillcolor="yellow", pencolor="black", pensize=10)
  color.begin_fill()
  color.right(135)
  color.circle(r, 360, 4)
  color.end_fill()
  color.left(135)


def gray():
  color.pen(fillcolor="gray", pencolor="black", pensize=10)
  color.begin_fill()
  color.right(135)
  color.circle(r, 360, 4)
  color.end_fill()
  color.left(135)


#geeksforgeeks.org
def make_list(string):
  chars = []
  chars[:0] = string
  return chars

def set_word(string):
  string = ""
  string = words[rand.randint(0, 8438)]
  return string


def write_word(list):
  w = 0
  small = ["l", "i", "j", "f", "z", "r", "t"]
  for step in range(5):
    if(list[w] == "w"):
      writer.back(4)
      writer.write(list[w], font=("Arial", 33, "bold"))
      writer.forward(4)
    elif (list[w] == "m"):
      writer.back(6)
      writer.write(list[w], font=("Arial", 33, "bold"))
      writer.forward(6)
    elif (list[w] in small):
      writer.forward(6)
      writer.write(list[w], font=("Arial", 33, "bold"))
      writer.back(6)
    else:
      writer.write(list[w], font=("Arial", 34, "bold"))

    writer.forward(50)
    w += 1


def check_letter(list, cw):
  check = make_list(cw)
  for i in range(5):
    if (list[i] == check[i]):
      green()
      color.forward(50)

    #digitalocean.com
    if (list[i] in check):
      if (list[i] != check[i]):
        yellow()
        color.forward(50)
  
    #digitalocean.com
    if (list[i] not in check):
      gray()
      color.forward(50)

def restart():
  writer.clear()
  color.clear()
  color.goto(cx, cy)
  writer.goto(xpl, ypl)
    
def scores(int1, int2):
  score.goto(80, 65)
  score.clear()
  score.write(int1, font=("Arial", 12, "bold"))
  score.forward(100)
  score.write(int2, font=("Arial", 12, "bold"))
          


def guess_word():
  guess = ""
  cw = ""
  cw = set_word(cw)
  y = 50
  win = 0
  lose = 0
  an = "y"
  while (an != 'n'):
    an = input("Do you want to play? (y/n): ")
    if (an == 'n'):
      break
  
    while (guess != cw):
      guess = input("Guess a five letter word: ")    
      char = make_list(guess)
      check_letter(char, cw)
      write_word(char)
      y -= 50
      writer.goto(xpl, y)
      color.goto(cx, y + 47)
      #print(guess + " = " + cw)
      if(guess == cw):
        break
      if (y == -200):
        break
        
    if (guess == cw):
      win+= 1
      print("You found the word!")
      scores(win, lose)
      cw = set_word(cw)
      restart()    
      y = 50
    else:
      lose+= 1
      print("The word was " + cw)
      cw = set_word(cw)
      restart()        
    

  


guess_word()
