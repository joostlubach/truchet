import sys
from time import sleep

from canvas import BoardCanvas
from game import Game
from setup import setup
from tiles import TILES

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

def toggle_pause(_event):
  if game.paused:
    game.resume()
    print("▶  RESUMED\n")
  else:
    game.pause()
    print("\n\n⏸  PAUSED")
    game.board.print()

def ensure_canvas():
  global canvas
  canvas = BoardCanvas(game.board)
  canvas.show()
  canvas.draw()
  canvas.root.bind('<space>', toggle_pause)

def on_step(step: int):
  if slow:
    sleep(0.1)
  if canvas and not canvas.is_alive():
      raise SystemExit(2)

def on_idle():
  if canvas:
    canvas.root.update()
    canvas.root.update_idletasks()
  sleep(0.1)
  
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
    game.on_idle(on_idle)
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