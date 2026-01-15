import random
import sys
from types import NoneType
from typing import List, Tuple
import board_canvas
from board_canvas import BoardCanvas

# Enable unbuffered stdout for single character output
sys.stdout.reconfigure(line_buffering=True)
sys.stdout.flush()

TILES = [
  0b100100,
  0b110000,
  0b111010,
  0b100101,
  0b010001,
  0b110100,
  0b110110,
  0b101001,
  0b011001,
  0b110011,
  0b000101,
  0b010010,
  0b101100,
  0b110001,
  0b110101,
  0b010011,
  0b001001,
  0b111101,
  0b011011,
]

# Hexagonal board with 19 tiles (Catan-style layout)
# Each tile is a list of tuples: (adjacent_place, connecting_side)
# Side indices: 0=top-right, 1=right, 2=bottom-right, 3=bottom-left, 4=left, 5=top-left (clockwise)

BOARD = [
    # Tile 0 (top row, left)
    [(3, 3), (4, 2), (1, 1)],
    
    # Tile 1 (top row, middle)
    [(0, 4), (4, 3), (5, 2), (2, 1)],
    
    # Tile 2 (top row, right)
    [(1, 4), (5, 3), (6, 2)],
    
    # Tile 3 (second row, left)
    [(0, 0), (8, 2), (4, 1)],
    
    # Tile 4 (second row)
    [(1, 0), (0, 5), (3, 4), (8, 3), (9, 2), (5, 1)],
    
    # Tile 5 (second row)
    [(2, 0), (1, 5), (4, 4), (9, 3), (10, 2), (6, 1)],
    
    # Tile 6 (second row, right)
    [(2, 5), (5, 4), (10, 3), (11, 2)],
    
    # Tile 7 (middle row, leftmost)
    [(8, 1), (12, 2)],
    
    # Tile 8 (middle row)
    [(7, 4), (3, 5), (4, 0), (12, 3), (13, 2), (9, 1)],
    
    # Tile 9 (middle row, center)
    [(8, 4), (4, 5), (5, 0), (13, 3), (14, 2), (10, 1)],
    
    # Tile 10 (middle row)
    [(9, 4), (5, 5), (6, 0), (14, 3), (15, 2), (11, 1)],
    
    # Tile 11 (middle row, rightmost)
    [(10, 4), (6, 5), (15, 3)],
    
    # Tile 12 (fourth row, left)
    [(7, 5), (8, 0), (13, 1), (16, 2)],
    
    # Tile 13 (fourth row)
    [(12, 4), (8, 5), (9, 0), (16, 3), (17, 2), (14, 1)],
    
    # Tile 14 (fourth row)
    [(13, 4), (9, 5), (10, 0), (17, 3), (18, 2), (15, 1)],
    
    # Tile 15 (fourth row, right)
    [(14, 4), (10, 5), (11, 0), (18, 3)],
    
    # Tile 16 (bottom row, left)
    [(12, 5), (13, 0), (17, 1)],
    
    # Tile 17 (bottom row, middle)
    [(16, 4), (13, 5), (14, 0), (18, 1)],
    
    # Tile 18 (bottom row, right)
    [(17, 4), (14, 5), (15, 0)]
]

BOARD_EDGES = {
  0: [(4, 1), (5, 0), (0, 1)],
  1: [(5, 0), (0, 1)],
  2: [(5, 0), (0, 1), (1, 0)],
  6: [(2, 1), (3, 0), (4, 1)],
  11: [(2, 1), (3, 0)],
  15: [(2, 1), (3, 0), (4, 1)],
  18: [(0, 0), (1, 1), (2, 0)],
  17: [(0, 0), (1, 1)],
  16: [(0, 0), (1, 1), (2, 0)],
  7: [(0, 0), (1, 1)],
  3: [(0, 0), (1, 1), (2, 0)],
}

def rol6(x, n=1):
    n %= 6
    return ((x << n) | (x >> (6 - n))) & 0b111111

def ror6(x, n=1):
    n %= 6
    return ((x >> n) | (x << (6 - n))) & 0b111111

def may_place_tile(place, tile):
  rotated_tile = tile
  board_edges = BOARD_EDGES.get(place) or []
  neighbors = BOARD[place]
  
  for rotation in range(6):
    # Check board edges
    valid = True
    for side, edge_polarity in board_edges:
      if ((rotated_tile >> side) & 1) == edge_polarity:
        valid = False
        break
    
    if valid:
      # Check neighbors
      for nbplace, side in neighbors:
        nbentry = board[nbplace]
        if nbentry is not None:
          nbtile, nbrotation = nbentry
          nbside = (side + 3) % 6
          nbpolarity = (nbtile >> ((nbside + nbrotation) % 6)) & 1
          if ((rotated_tile >> side) & 1) == nbpolarity:
            valid = False
            break
      
      if valid:
        return rotation
    
    # Rotate tile for next iteration
    rotated_tile = ror6(rotated_tile)
  
  return None

def place_any_tile(place, tiles):
  for i, tile in enumerate(tiles):
    rotation = may_place_tile(place, tile)
    if rotation is not None:
      board[place] = (tile, rotation)
      tiles.pop(i)
      return True
  return False

# type Placement = Tuple[int, int]  # (tile, rotation)

# board: List[Placement | NoneType]
board = [None] * 19

backtrace: List = []

attempts = 0
MAX_ATTEMPTS = 100000

def solve():
  """Iterative backtracking algorithm - tries all tiles for each place."""
  global attempts

  canvas = BoardCanvas(board)
  canvas.show()
  
  place = 0
  tiles = random.sample(TILES.copy(), len(TILES))
  
  while True:
    if not canvas.is_alive():
        break

    # Safety check
    attempts += 1
    if attempts > MAX_ATTEMPTS:
      print(f"\n\n⚠ Stopped after {MAX_ATTEMPTS} attempts")
      return False
    
    # Success - all tiles placed
    if place >= 19:
      return True
    
    sys.stdout.write('.')
    sys.stdout.flush()
    canvas.draw()

    # Try remaining tiles for current place
    if place_any_tile(place, tiles):
      backtrace.append((place, tiles.copy()))
      place += 1
    else:
      # Tile could not be placed.

      if not backtrace:
        # Can't backtrack further we're done.
        return False

      sys.stdout.write('⟲')
      sys.stdout.flush()

      place, tiles = backtrace.pop()

      tile, _ = board[place]
      tiles.append(tile)
      


if __name__ == "__main__":
  # Run the solver
  print("Starting solver...")
  print(f"Total tiles: {len(TILES)}")
  print("="*50)

  if solve():
    print("\n\n" + "="*50)
    print("✓ SOLUTION FOUND!")
    print("="*50)
    print("Board:")
    placements = [(place, tile, rotation) for place, (tile, rotation) in enumerate(board)]
    for place, tile, rotation in placements:
      print(f"  Place {place}: tile {bin(tile)} rotated {rotation} times")
    
  else:
    print("\n\n" + "="*50)
    print("✗ NO SOLUTION FOUND")
    print("="*50)