import random


class Stack:
  
  def __init__(self, tiles: list[int]):
    self.tilenums = list(range(1, len(tiles) + 1))

  def reset(self):
    self.tilenums = list(range(1, len(self.tilenums) + 1))

  def copy(self):
    new_stack = Stack([])
    new_stack.tilenums = self.tilenums.copy()
    return new_stack
  
  def size(self):
    return len(self.tilenums)
  
  def index(self, index):
    return self.tilenums[index]

  def shuffle(self):
    self.tilenums = random.sample(self.tilenums, len(self.tilenums))

  def remove(self, tilenum):
    self.tilenums.remove(tilenum)

