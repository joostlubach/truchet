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
  pattern1(game)
  pass

def pattern1(game: Game):
  game.lock_rotations(4, [2, 5])
  game.lock_rotations(5, [3, 6])
  game.lock_rotations(8, [1, 4])
  game.lock_rotations(10, [1, 4])
  game.lock_rotations(13, [0, 3])
  game.lock_rotations(14, [2, 5])