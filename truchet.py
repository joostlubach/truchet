from operator import le
import signal
import sys
from time import sleep
from turtle import back
from typing import List
from canvas import BoardCanvas
from game import Game
from stack import Stack
from tiles import TILES
from setup import setup

# Check for visualization flag
visualize = '-vis' in sys.argv
plot = '-plot' in sys.argv
slow = '-slow' in sys.argv
silent = '-silent' in sys.argv
paused = '-paused' in sys.argv
rnd = '-rnd' in sys.argv

# Enable unbuffered stdout for single character output
sys.stdout.reconfigure(line_buffering=True)
sys.stdout.flush()

game: Game = Game(TILES)
canvas: BoardCanvas | None = None

def toggle_pause():
  game.pause()
  if game.paused:
    print("\n\n⏸  PAUSED")
    game.board.print()
  else:
    print("▶  RESUMED\n")

def ensure_canvas():
  global canvas
  canvas = BoardCanvas(game.board)
  canvas.show()
  canvas.draw()
  canvas.root.bind('<space>', toggle_pause)

def on_step(_step):
  if slow:
    sleep(0.1)
  if canvas and not canvas.is_alive():
      raise SystemExit(2)
  
def on_place_tile(_place, _tilenum, _rotation):
  if not silent:
    sys.stdout.write('.')
    sys.stdout.flush()

  if canvas:
    canvas.draw()

def on_backtrack(_place, _tilenum, _rotation):
  if not silent:
    sys.stdout.write('⇠')
    sys.stdout.flush()

  if canvas:
    canvas.draw()

if __name__ == '__main__':
  try:
    setup(game)

    if rnd:
      game.stack.shuffle()

    if visualize:
      ensure_canvas()

    game.on_step(on_step)
    game.on_place_tile(on_place_tile)
    game.on_backtrack(on_backtrack)
    result = game.solve()

    if result:
      print("✅ Solved!")
      game.board.print()

      if plot:
        ensure_canvas()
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