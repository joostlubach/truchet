from time import sleep
from typing import Callable

from board import BOARD_SIZE, Board
from solver import Solver
from stack import Stack


class Game:
  def __init__(self, random: bool = False, alt: bool = False):
    self.board = Board()
    self.stack = Stack(random)
    self.alt = alt

    self.paused: bool = False
    self.placed_tiles: dict[int, tuple[int, int]] = {}
    self.locked_rotations: dict[int, int] = {}
    self.current_solver: Solver | None = None

    self.reset()

    self.on_prepared_callback: Callable[[Game], None] | None = None
    self.on_step_callback: Callable[[Game], None] | None = None
    self.on_idle_callback: Callable[[Game], None] | None = None
    self.on_place_tile_callback: Callable[[Game, int, int, int], None] | None = None
    self.on_backtrack_callback: Callable[[Game, int, int, int], None] | None = None

  def on_prepared(self, fn: 'Callable[[Game], None]'):
    self.on_prepared_callback = fn

  def on_step(self, fn: 'Callable[[Game], None]'):
    self.on_step_callback = fn

  def on_idle(self, fn: 'Callable[[Game], None]'):
    self.on_idle_callback = fn

  def on_place_tile(self, fn: 'Callable[[Game, int, int, int], None]'):
    self.on_place_tile_callback = fn

  def on_backtrack(self, fn: 'Callable[[Game, int, int, int], None]'):
    self.on_backtrack_callback = fn

  def reset(self):
    self.current_solver = None
    self.board.reset()
    self.stack.reset()

  def pause(self):
    self.paused = True
  
  def resume(self):
    self.paused = False

  def lock_rotations(self, place: int, rotations: list[int]):
    self.locked_rotations[place] = rotations

  def place_tile(self, place, tilenum, rotation):
    self.placed_tiles[place] = (tilenum, rotation)

  def solve(self):
    self.reset()

    # If there are any pre-placed tiles, remove them from the stack.
    for (place, (tilenum, rotation)) in self.placed_tiles.items():
      self.stack.remove(tilenum)
      self.board.place_tile(place, tilenum, rotation)

    self.on_prepared_callback and self.on_prepared_callback(self)

    solver = Solver(self, self.remaining_places(), self.locked_rotations, self.alt)
    self.current_solver = solver

    try:
      solved = solver.solve()
      return (solved, solver.step)
    finally:
      self.current_solver = None
    
  def remaining_places(self):
    # Build a list of all places to solve by taking away all pre-placed tiles and those solved before.
    places = list(range(BOARD_SIZE))
    for place in self.placed_tiles.keys():
      places.remove(place)
    return places

  
