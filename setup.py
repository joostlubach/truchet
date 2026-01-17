from game import Game


def setup(game: Game):
  # pattern2(game)
  pass

def pattern1(game: Game):
  game.place_tile(4, 1, 2)
  game.place_tile(5, 2, 3)
  game.place_tile(8, 3, 1)
  game.place_tile(10, 4, 4)
  game.place_tile(13, 5, 0)
  game.place_tile(14, 6, 5)

def pattern2(game: Game):
  game.place_tile(4, 1, 5)
  game.place_tile(5, 2, 0)
  game.place_tile(8, 3, 4)
  game.place_tile(10, 4, 1)
  game.place_tile(13, 5, 3)
  game.place_tile(14, 6, 2)
