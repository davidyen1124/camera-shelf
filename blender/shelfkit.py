"""Where everything on the shelf stands, in mm: x along the board, -y towards the viewer, z = 0 on top of the board. The wall is at y = 120."""
CAMS = dict(compact=(-650, -30, 8), instant=(-390, -12, -7), digital=(-130, -26, 13), twin=(130, 2, -10), rangefinder=(390, 14, 16), oneuse=(650, -28, -11))      # x, y, turn
L, D, T = 1700, 240, 45; WALL = 120.
