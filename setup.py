from game import Game

# -------------
# Setup-routine
# -------------
#
# Gebruik dit om alvast dingen op het bord te leggen. Hoe werkt het?
#
# game.place_tile(plaats, tegelnummer, rotatie)
#
# Plaatsnummers:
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
# Tegelnummering is op basis van de volgorde in tiles.py, beginnend bij 1. Ook als je 
# -rnd doet, dus willekeurige volgorde, kun je hier van de volgorde in tiles.py uitgaan.
#
# Rotatie gaat rechtsom, dus 0 is rechtop, 1 is 60 graden met de klok mee, etc.
# Deze patterns zijn trouwens onoplosbaar. Succes!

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
