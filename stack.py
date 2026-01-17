import random


class Stack:
  
  def __init__(self, tiles: list[int]):
    self.remaining = list(range(len(tiles)))

  def copy(self):
    new_stack = Stack([])
    new_stack.remaining = self.remaining.copy()
    return new_stack
  
  def size(self):
    return len(self.remaining)
  
  def index(self, index):
    return self.remaining[index]

  def shuffle(self):
    self.remaining = random.sample(self.remaining, len(self.remaining))

  def remove(self, tilenum):
    self.remaining.remove(tilenum)

