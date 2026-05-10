from enum import Enum

import numpy as np

NEIGHBORS = np.array(((1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)))


class HexState(Enum):
    FREE = 0
    RED = 1
    BLACK = 2

    def __str__(self):
        return self.name


class Hex:
    def __init__(self, pos=None, state: HexState = HexState.FREE):
        self.pos = np.array(pos)
        self.state = state

    def __add__(self, other):
        return Hex(self.pos + other.pos)

    def __sub__(self, other):
        return Hex(self.pos - other.pos)

    def __eq__(self, other):
        return np.array_equal(self.pos, other.pos)

    def __str__(self):
        return str(self.state)

    def __repr__(self):
        return str(self)

    def __hash__(self):
        return hash((self.q, self.r))

    @property
    def q(self):
        return self.pos[0]

    @property
    def r(self):
        return self.pos[1]

    @property
    def s(self):
        return -self.q - self.r

    def neighbors(self):
        return [(self.q + dq, self.r + dr) for dq, dr in NEIGHBORS]
