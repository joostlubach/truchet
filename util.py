def rol6(x, n=1):
  """Rotate left a 6-bit number x by n positions."""
  n = n % 6
  return ((x << n) & 0b111111) | (x >> (6 - n))

def ror6(x, n=1):
  """Rotate right a 6-bit number x by n positions."""
  n = n % 6
  return (x >> n) | ((x << (6 - n)) & 0b111111)