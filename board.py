from types import NoneType

from tiles import TILES
from util import rol6


class Board:

  def __init__(self):
    # (tilenum, rotation) or None
    self.placements: list[tuple[int, int] | NoneType] = [None] * BOARD_SIZE

  def reset(self):
    self.placements = [None] * BOARD_SIZE

  def get(self, place):
    return self.placements[place]

  def place_tile(self, place, tilenum, rotation):
    self.placements[place] = (tilenum, rotation)

  def remove_tile(self, place):
    self.placements[place] = None
    
  def next_available_place(self, start = 0):
    for place in range(start, 19):
      if self.placements[place] is None:
        return place
    return None

  def prev_available_place(self, start = 18):
    for place in range(start, -1, -1):
      if self.placements[place] is None:
        return place
    return None
  
  def may_place_tile_with_rotation(self, place, tilenum, rotation):
    tile = TILES.get(tilenum)
    tile = rol6(tile, rotation)

    board_edges = BOARD_EDGES.get(place) or []
    neighbors = NEIGHBORS[place]

    # Check board edges
    for side, edge_polarity in board_edges:
      if ((tile >> side) & 1) == edge_polarity:
        return False

    # Check neighbors
    for nbplace, side in neighbors:
      nbentry = self.placements[nbplace]
      if nbentry is None:
        continue

      nbtilenum, nbrotation = nbentry
      nbtile = rol6(TILES.get(nbtilenum), nbrotation)
      nbside = (side + 3) % 6

      if ((tile >> side) & 1) == (nbtile >> nbside) & 1:
        return False
        
    return True

  def print(self):
    for place in range(19):
      entry = self.placements[place]
      if entry is not None:
        tilenum, rotation = entry
        tile = TILES.get(tilenum)
        print(f"[{place:2d}] {tilenum:02d} (0b{tile:06b}) (↻{rotation} = 0b{rol6(tile, rotation):06b})")
      else:
        print(f"[{place:2d}] Empty")



# Hexagonal board with 19 tiles (Catan-style layout)
# Each tile is a list of tuples: (adjacent_place, connecting_side)
# Side indices: 0=top-right, 1=right, 2=bottom-right, 3=bottom-left, 4=left, 5=top-left (clockwise)

# Visual representation of the board layout:
#
#         0     1     2
#
#       3    4     5     6
#
#    7    8     9    10    11
#
#      12    13   14    15
#
#         16    17   18
#
# This represents a hexagonal board in a Catan-style layout

# Visual reprentation of the sides of a tile (0 top right):
#
#        5  0
#      4      1
#        3  2

BOARD_SIZE = 19

NEIGHBORS = [
  # Place 0. Connects to places 1 on the right, 3 below left, 4 below right
  [(1, 1), (3, 4), (4, 3)],
  # Place 1. Connects to places 0 left, 2 right, 4 below left, 5 below right
  [(0, 4), (2, 1), (4, 3), (5, 2)],
  # Place 2. Connects to places 1 left, 5 below left, 6 below right
  [(1, 4), (5, 3), (6, 2)],
  # Place 3. Connects to places 0 above right, 4 right, 7 below left, 8 below right
  [(0, 0), (4, 1), (7, 3), (8, 2)],
  # Place 4. Connects to places 0 above left, 1 above right, 3 left, 5 right, 8 below left, 9 below right
  [(0, 5), (1, 0), (3, 4), (5, 1), (8, 3), (9, 2)],
  # Place 5. Connects to places 1 above left, 2 above right, 4 left, 6 right, 9 below left, 10 below right
  [(1, 5), (2, 0), (4, 4), (6, 1), (9, 3), (10, 2)],
  # Place 6. Connects to places 2 above left, 5 left, 10 below left, 11 below right
  [(2, 5), (5, 4), (10, 3), (11, 2)],
  # Place 7. Connects to places 3 above right, 8 right, 12 below right
  [(3, 0), (8, 1), (12, 2)],
  # Place 8. Connects to places 3 above left, 4 above right, 7 left, 9 right, 12 below left, 13 below right
  [(3, 5), (4, 0), (7, 4), (9, 1), (12, 3), (13, 2)],
  # Place 9. Connects to places 4 above left, 5 above right, 8 left, 10 right, 13 below left, 14 below right
  [(4, 5), (5, 0), (8, 4), (10, 1), (13, 3), (14, 2)],
  # Place 10. Connects to places 5 above left, 6 above right, 9 left, 11 right, 14 below left, 15 below right
  [(5, 5), (6, 0), (9, 4), (11, 1), (14, 3), (15, 2)],
  # Place 11. Connects to places 6 above left, 10 left, 15 below left
  [(6, 5), (10, 4), (15, 3)],
  # Place 12. Connects to places 7 above left, 8 above right, 13 right, 16 below right
  [(7, 5), (8, 0), (13, 1), (16, 2)],
  # Place 13. Connects to places 8 above left, 9 above right, 12 left, 14 right, 16 below left, 17 below right
  [(8, 5), (9, 0), (12, 4), (14, 1), (16, 3), (17, 2)],
  # Place 14. Connects to places 9 above left, 10 above right, 13 left, 15 right, 17 below left, 18 below right
  [(9, 5), (10, 0), (13, 4), (15, 1), (17, 3), (18, 2)],
  # Place 15. Connects to places 10 above left, 11 above right, 14 left, 18 below left
  [(10, 5), (11, 0), (14, 4), (18, 3)],
  # Place 16. Connects to places 12 above left, 13 above right, 17 right
  [(12, 5), (13, 0), (17, 1)],
  # Place 17. Connects to places 13 above left, 14 above right, 16 left, 18 right
  [(13, 5), (14, 0), (16, 4), (18, 1)],
  # Place 18. Connects to places 14 above left, 15 above right, 17 left
  [(14, 5), (15, 0), (17, 4)],
]

BOARD_EDGES = {
  0: [(4, 1), (5, 0), (0, 1)],
  1: [(5, 0), (0, 1)],
  2: [(5, 0), (0, 1), (1, 0)],
  6: [(0, 1), (1, 0)],
  11: [(0, 1), (1, 0), (2, 1)],
  15: [(1, 0), (2, 1)],
  18: [(1, 0), (2, 1), (3, 0)],
  17: [(2, 0), (3, 0)],
  16: [(2, 1), (3, 0), (4, 1)],
  12: [(3, 0), (4, 1)],
  7: [(3, 0), (4, 1), (5, 0)],
  3: [(4, 1), (5, 0)],
}
