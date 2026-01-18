import sys
import typing
from time import sleep
from typing import Callable

from board import Board
from stack import Stack
from tiles import TILES

if typing.TYPE_CHECKING:
  from game import Game


class Solver:
  def __init__(self, game: 'Game', places: list[int], locked_rotations: dict[int, list[int]] = {}, alt: bool = False):
    self.game = game

    # Remember which places to solve, and any locked rotations.
    self.places = places
    self.locked_rotations = locked_rotations

    # Move the places to solve for the locked rotations to the start of the list, just for a more
    # pleasant visualization.
    if alt:
      locked_places = [place for place in places if place in locked_rotations]
      unlocked_places = [place for place in places if place not in locked_rotations]
      self.places = locked_places + unlocked_places

    # Step counter.
    self.step: int = -1

    # Create an empty back trace.
    self.backtrace: list[tuple[int, int, int, 'Stack']] = []

    # Reset solving indices. Start rotation_index with -1 because we'll call advance() first.
    self.rotation_index: int = -1
    self.tile_index: int = 0
    self.place_index: int = 0


  def reset(self):
    self.step = -1
    self.backtrace = []

    self.rotation_index = -1
    self.tile_index = 0
    self.place_index = 0

  @property
  def board(self):
    return self.game.board

  @property  
  def stack(self):
    return self.game.stack
  
  @stack.setter
  def stack(self, value):
    self.game.stack = value

  @property
  def place(self):
    return self.places[self.place_index]

  @property
  def tilenum(self):
    return self.stack.index(self.tile_index)

  @property
  def tile(self):
    return TILES[self.tilenum]

  @property
  def valid_rotations(self):
    if self.place in self.locked_rotations:
      return self.locked_rotations[self.place]
    else:
      return list(range(6))

  @property
  def rotation(self):
    return self.valid_rotations[self.rotation_index]
  
  def advance(self):
    self.rotation_index += 1
    if self.rotation_index >= len(self.valid_rotations):
      self.rotation_index = 0
      self.tile_index += 1
  
  def may_advance(self):
    if self.rotation_index < len(self.valid_rotations) - 1:
      return True
    if self.tile_index < self.stack.size() - 1:
      return True
    return False

  def solve(self):
    self.reset()

    # Do a quick check if we can even start.
    if not self.may_advance():
      return False

    while True:
      # Check if paused
      if self.game.paused:
        self.game.on_idle_callback and self.game.on_idle_callback(self)
        continue
      
      self.step += 1
      self.game.on_step_callback and self.game.on_step_callback(self, self.step)

      self.advance()

      if self.board.may_place_tile_with_rotation(self.place, self.tilenum, self.rotation):
        # Keep track of this placed tile for backtracking.
        self.append_backtrace()

        # Remove the tile, place it on the board, and move to the next available place.
        self.board.place_tile(self.place, self.tilenum, self.rotation)

        # Call the callback.
        self.game.on_place_tile_callback and self.game.on_place_tile_callback(self, self.place, self.tilenum, self.rotation)

        # Remove the tile from the stack.
        self.stack.remove(self.tilenum)

        # If this was the last place, we've found a solution.
        if self.place_index == len(self.places) - 1:
          return True

        # Advance to the next place and reset tile/rotation indices.
        self.place_index += 1
        self.rotation_index = -1
        self.tile_index = 0

      if not self.may_advance():
        # No other options left for this place. Backtrack until we can try the next rotation or tile.
        # If the back trace is empty, we haven't found a solution.
        if not self.backtrack():
          return False
    
  def append_backtrace(self):
    self.backtrace.append((
      self.place_index,
      self.tile_index,
      self.rotation_index,
      self.stack.copy()
    ))

  def backtrack(self):
    while True:
      if len(self.backtrace) == 0:
        return False

      (
        self.place_index,
        self.tile_index,
        self.rotation_index,
        self.stack
      ) = self.backtrace.pop()

      self.board.remove_tile(self.place)
      self.game.on_backtrack_callback and self.game.on_backtrack_callback(self, self.place, self.tilenum, self.rotation)

      if self.may_advance():
        return True

  def print_backtrace(self):
    for (place_index, tile_index, rotation_index, stack) in self.backtrace:
      place = self.places[place_index]
      tilenum = stack.index(tile_index)

      valid_rotations = []
      if place in self.locked_rotations:
        valid_rotations = self.locked_rotations[place]
      else:
        valid_rotations = list(range(6))
      rotation = valid_rotations[rotation_index]

      print(f'[[{place_index}] {place}]: [{tile_index}] {tilenum} (↻[{rotation_index}] {rotation}), remaining: {stack.tilenums}')