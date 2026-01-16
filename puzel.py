from operator import le
import random
import signal
import sys
from time import sleep
from typing import List
from board_canvas import BoardCanvas

# Enable unbuffered stdout for single character output
sys.stdout.reconfigure(line_buffering=True)
sys.stdout.flush()

TILES = [
  0b100100, # 01
  0b110000, # 02
  0b111010, # 03
  0b100101, # 04
  0b010001, # 05
  0b110100, # 06
  0b110110, # 07
  0b101001, # 08
  0b011001, # 09
  0b110011, # 10
  0b000101, # 11
  0b010010, # 12
  0b101100, # 13
  0b110001, # 14
  0b110101, # 15
  0b010011, # 16
  0b001001, # 17
  0b111101, # 18
  0b011011, # 19
]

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

NEIGHBORS = [
  # Place 0. Connects to places 1 on the right, 3 below left, 4 below right
  [(1, 1), (3, 4), (4, 3)],
  # Place 1. Connects to places 0 left, 2 right, 4 below left, 5 below right
  [(0, 4), (2, 1), (4, 5), (5, 3)],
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
  [(7, 0), (8, 1), (13, 1), (16, 2)],
  # Place 13. Connects to places 8 above left, 9 above right, 12 left, 14 right, 16 below left, 17 below right
  [(8, 5), (9, 0), (12, 4), (14, 1), (16, 3), (17, 2)],
  # Place 14. Connects to places 9 above left, 10 above right, 13 left, 15 right, 17 below left, 18 below right
  [(9, 5), (10, 0), (13, 4), (15, 1), (17, 3), (18, 2)],
  # Place 15. Connects to places 10 above left, 11 above right, 14 left, 18 below left
  [(10, 5), (11, 0), (14, 4), (18, 3)],
  # Place 16. Connects to places 12 above left, 13 above right, 17 right
  [(12, 0), (13, 1), (17, 1)],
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

def rol6(x, n=1):
    n %= 6
    return ((x << n) | (x >> (6 - n))) & 0b111111

def ror6(x, n=1):
    n %= 6
    return ((x >> n) | (x << (6 - n))) & 0b111111

def may_place_tile_with_rotation(place, tile_index, rotation):
  tile = rol6(TILES[tile_index], rotation)

  board_edges = BOARD_EDGES.get(place) or []
  neighbors = NEIGHBORS[place]

  # Check board edges
  for side, edge_polarity in board_edges:
    if ((tile >> side) & 1) == edge_polarity:
      return False

  # Check neighbors
  for nbplace, side in neighbors:
    nbentry = board[nbplace]
    if nbentry is None:
      continue

    nbtile_index, nbrotation = nbentry
    nbtile = rol6(TILES[nbtile_index], nbrotation)
    nbside = (side + 3) % 6

    if ((tile >> side) & 1) == (nbtile >> nbside) & 1:
      return False
      
  return True

def may_place_tile(place, tile_index):
  for rotation in range(6):
    if may_place_tile_with_rotation(place, tile_index, rotation):
      return rotation
  
  return None

def place_tile(place, tile_indexes, index, rotation):
  tile = tile_indexes[index]
  tile_indexes.pop(index)
  board[place] = (tile, rotation)

def place_valid_tile(place, tile_indexes):
  for i, tile_index in enumerate(tile_indexes):
    rotation = may_place_tile(place, tile_index)
    if rotation is not None:
      place_tile(place, tile_indexes, i, rotation)
      return True
  return False

# type Placement = Tuple[int, int]  # (tile, rotation)
board = [None] * 19

def solve(tile_indexes = list(range(len(TILES)))):
  backtrace: List = []
  
  place = 0
  while board[place] is not None:
    place += 1

  if rnd:
    tile_indexes = random.sample(tile_indexes, len(tile_indexes))
  
  while True:
    if canvas and not canvas.is_alive():
        raise SystemExit(2)
    
    if interrupted:
        raise KeyboardInterrupt()
    
    # Check if paused
    if paused:
      if canvas:
        canvas.root.update()  # Keep window responsive
      sleep(0.05)  # Small delay to reduce CPU usage
      continue

    if slow:
      sleep(0.1)
    
    if not silent:
      sys.stdout.write('.')
      sys.stdout.flush()

    if canvas:
      canvas.draw()

    # Try remaining tiles for current place
    if place_valid_tile(place, tile_indexes):
      backtrace.append((place, tile_indexes.copy()))
      # go to the next unfilled place
      place += 1
      while board[place] is not None:
        place += 1
      if place == 19:
        return True

    else:
      # Tile could not be placed.

      if not backtrace:
        # Can't backtrack further we're done.
        return False

      if not silent:
        sys.stdout.write('⟲')
        sys.stdout.flush()

      place, tile_indexes = backtrace.pop()
      board[place] = None

def toggle_pause(event=None):
  global paused
  paused = not paused
  if paused:
    print("\n\n⏸  PAUSED")
    print_board(board)
  else:
    print("▶  RESUMED\n")

def print_board(board):
  for place in range(19):
    entry = board[place]
    if entry is not None:
      tile_index, rotation = entry
      tile = TILES[tile_index]
      print(f"[{place:2d}] {tile_index + 1:02d} (0b{tile:06b}) (⟲{rotation} = 0b{rol6(tile, rotation):06b})")
    else:
      print(f"[{place:2d}] Empty")

# Flag for Ctrl+C handling
interrupted = False

def signal_handler(sig, frame):
    global interrupted
    interrupted = True

signal.signal(signal.SIGINT, signal_handler)

# Check for visualization flag
visualize = '-vis' in sys.argv
slow = '-slow' in sys.argv
silent = '-silent' in sys.argv
paused = '-paused' in sys.argv
rnd = '-rnd' in sys.argv

if visualize:
  canvas = BoardCanvas(board)
  canvas.show()
  canvas.root.bind('<space>', toggle_pause)
else:
  canvas = None

if __name__ == "__main__":
  try:
    tile_indexes = list(range(len(TILES)))

    place_tile(4, tile_indexes, 0, 2)
    place_tile(5, tile_indexes, 0, 3)
    place_tile(8, tile_indexes, 0, 4)
    place_tile(10, tile_indexes, 0, 4)
    place_tile(13, tile_indexes, 0, 0)
    place_tile(14, tile_indexes, 0, 5)

    canvas.draw()

    result = solve(tile_indexes)

    if result:
      print("✅ Solved!")
      print_board(board)
      if canvas:
        canvas.draw()
        canvas.root.mainloop()
      else:
        sys.exit(0)
    else:
      print("❌ No solution found")
      sys.exit(1)
  except KeyboardInterrupt:
    print("\n\n🛑 Interrupted by user.")
    if canvas:
      canvas.close()