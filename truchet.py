import sys
from time import sleep

from canvas import BoardCanvas
from game import Game
from setup import setup
from stack import Stack
from tiles import TILES

# Check for visualization flag
visualize = '-vis' in sys.argv
plot = '-plot' in sys.argv
slow = '-slow' in sys.argv
silent = '-silent' in sys.argv
paused = '-paused' in sys.argv
rnd = '-rnd' in sys.argv
alt = '-alt' in sys.argv

# Enable unbuffered stdout for single character output
sys.stdout.reconfigure(line_buffering=True)
sys.stdout.flush()

game: Game = Game(rnd, alt)
canvas: BoardCanvas | None = None

def toggle_pause(_event):
  if game.paused:
    game.resume()
    print("▶  RESUMED\n")
  else:
    game.pause()
    print("\n\n⏸  PAUSED")

    print("\n Board:")
    game.board.print()

    print("\n Backtrace:")
    game.current_solver.print_backtrace()

def ensure_canvas():
  global canvas
  canvas = BoardCanvas(game.board)
  canvas.show()
  canvas.root.bind('<space>', toggle_pause)

def on_prepared(game: Game):
  if canvas:
    canvas.draw()

def on_step(game: Game, step: int):
  if not silent and game.step % 100 == 0:
      sys.stdout.write(f'\n{game.step:5d} ')
  if canvas and not canvas.is_alive():
      raise SystemExit(2)

def on_idle(game: Game):
  if canvas:
    canvas.root.update()
    canvas.root.update_idletasks()
  sleep(0.1)
  
def on_place_tile(game: Game, _place, _tilenum, _rotation):
  if not silent:
    sys.stdout.write('.')
    sys.stdout.flush()
  if slow:
    sleep(0.1)
  if canvas:
    canvas.draw()

def on_backtrack(game: Game, _place, _tilenum, _rotation):
  if not silent:
    sys.stdout.write('⇠')
    sys.stdout.flush()

  if slow:
    sleep(0.1)

  if canvas:
    canvas.draw()

if __name__ == '__main__':
  try:
    setup(game)

    if paused:
      game.pause()

    if visualize:
      ensure_canvas()

    game.on_prepared(on_prepared)
    game.on_step(on_step)
    game.on_idle(on_idle)
    game.on_place_tile(on_place_tile)
    game.on_backtrack(on_backtrack)
    
    solved, steps = game.solve()

    if solved:
      print(f"\n✅ Solved in {steps} steps!")
      game.board.print()

      if plot:
        ensure_canvas()
      if canvas:
        canvas.draw()
        canvas.root.mainloop()
      else:
        sys.exit(0)
    else:
      print(f"❌ No solution found after {steps} steps.")
      sys.exit(1)

  except KeyboardInterrupt:
    print("\n\n🛑 Interrupted by user.")
    if canvas:
      canvas.close()