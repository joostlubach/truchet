from time import sleep
from typing import Callable

from board import Board
from stack import Stack


class Game:
  def __init__(self, tiles: list[int]):
    self.board = Board(tiles)
    self.stack = Stack(tiles)
    self.paused = False
    self.tiles = tiles

    self.backtrace: list[tuple[int, int, int, list[int]]] = []

    self.on_step_callback: Callable[[], None] | None = None
    self.on_idle_callback: Callable[[], None] | None = None
    self.on_place_tile_callback: Callable[[int, int, int], None] | None = None
    self.on_backtrack_callback: Callable[[int, int, int], None] | None = None

  def on_step(self, fn: Callable[[], None]):
    self.on_step_callback = fn

  def on_idle(self, fn: Callable[[], None]):
    self.on_idle_callback = fn

  def on_place_tile(self, fn: Callable[[int, int, int], None]):
    self.on_place_tile_callback = fn

  def on_backtrack(self, fn: Callable[[int, int, int], None]):
    self.on_backtrack_callback = fn

  def pause(self):
    self.paused = True
  
  def resume(self):
    self.paused = False

  def solve(self):
    step = -1
    remaining = self.stack.copy()

    self.backtrace = []

    # Keep track of the current place, tile, and rotation.
    place = self.board.next_available_place()
    tile_index = 0
    rotation = 0

    while True:
      # Check if paused
      if self.paused:
        self.on_idle_callback and self.on_idle_callback()
        continue

      step += 1
      self.on_step_callback and self.on_step_callback(step)
      tilenum = remaining.index(tile_index)

      if self.board.may_place_tile_with_rotation(place, self.tiles[tilenum], rotation):
        # Keep track of this placed tile for backtracking. Remember the last used tile index and rotation, and which
        # tiles remain to be placed.
        self.backtrace.append((place, tile_index, rotation, remaining.copy()))

        # Place the tile and advance to the next empty space.
        self.place_tile(place, tilenum, rotation, stack=remaining)
        place = self.board.next_available_place(place + 1)
        tile_index = 0
        rotation = 0

        self.on_place_tile_callback and self.on_place_tile_callback(place, tilenum, rotation)

        if place is None:
          return True


      else:

        # Try the next rotation, or the next tile if all rotations are tried.
        rotation += 1
        if rotation == 6:
          rotation = 0
          tile_index += 1

        if tile_index < remaining.size():
          continue

        # Backtrace until we can try the next rotation or tile.
        frame = self.backtrack()
        if frame is None:
          return False
      
        (place, tile_index, rotation, remaining) = frame

        # Try the next rotation, or the next tile if all rotations are tried.
        rotation += 1
        if rotation == 6:
          rotation = 0
          tile_index += 1

  def backtrack(self):
    while True:
      if not self.backtrace:
        return None

      (place, tile_index, rotation, remaining) = self.backtrace.pop()
      tilenum = remaining.index(tile_index)
      self.board.remove_tile(place)
      self.on_backtrack_callback and self.on_backtrack_callback(place, tilenum, rotation)

      if rotation < 5 or tile_index < remaining.size() - 1:
        return (place, tile_index, rotation, remaining)


  def place_tile(self, place, tilenum, rotation, *, stack = None):
    stack = self.stack if stack is None else stack
    stack.remove(tilenum)
    self.board.place_tile(place, tilenum, rotation)

