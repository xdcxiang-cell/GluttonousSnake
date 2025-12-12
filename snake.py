# -*- coding: utf-8 -*-
from collections import deque
from typing import Tuple

from settings import SCOPE_X, SCOPE_Y

Position = Tuple[int, int]


class Snake(object):
    def __init__(self):
        self.body = deque()
        self.direction = (1, 0)
        self._direction_unlocked = True
        self.reset()

    def reset(self):
        self.body.clear()
        self.body.append((2, SCOPE_Y[0]))
        self.body.append((1, SCOPE_Y[0]))
        self.body.append((0, SCOPE_Y[0]))
        self.direction = (1, 0)
        self._direction_unlocked = True

    def head(self):
        return self.body[0]

    def allow_direction_change(self):
        self._direction_unlocked = True

    def set_direction(self, new_direction):
        if not self._direction_unlocked or (new_direction[1] and self.direction[1]):
            return
        self.direction = new_direction
        self._direction_unlocked = False

    def next_head(self):
        return self.body[0][0] + self.direction[0], self.body[0][1] + self.direction[1]

    def move(self, grow):
        self.body.appendleft(self.next_head())
        if not grow:
            self.body.pop()

    def hits_wall(self, position= None):
        pos = position or self.next_head()
        return not (SCOPE_X[0] <= pos[0] <= SCOPE_X[1] and SCOPE_Y[0] <= pos[1] <= SCOPE_Y[1])

    def hits_self(self, position= None):
        pos = position or self.next_head()
        return pos in list(self.body)

    def occupies(self, position):
        return position in self.body

    def __iter__(self):
        return iter(self.body)

