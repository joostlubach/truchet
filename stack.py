import random

from tiles import TILES


class Stack:
  
  def __init__(self, random: bool = False):
    self.tilenums = list(range(1, len(TILES) + 1))
    self.random = random

  def reset(self):
    self.tilenums = list(range(1, len(TILES) + 1))
    if self.random:
      self.shuffle()

  def copy(self):
    new_stack = Stack(self.random)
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