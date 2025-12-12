# -*- coding: utf-8 -*-
"""蛇的实体逻辑"""
from collections import deque

from settings import SCOPE_X, SCOPE_Y


class Snake:
    """管理蛇身位置与方向"""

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
        if not self._direction_unlocked:
            return
        if (new_direction[0] and self.direction[0]) or (new_direction[1] and self.direction[1]):
            return
        self.direction = new_direction
        self._direction_unlocked = False

    def next_head(self):
        return self.body[0][0] + self.direction[0], self.body[0][1] + self.direction[1]

    def move(self, grow):
        self.body.appendleft(self.next_head())
        if not grow:
            self.body.pop()

    def __iter__(self):
        return iter(self.body)
    
    def hits_wall(self):
        head = self.head()
        return (
            head[0] < SCOPE_X[0]
            or head[0] > SCOPE_X[1]
            or head[1] < SCOPE_Y[0]
            or head[1] > SCOPE_Y[1]
        )
    
    def hits_self(self, head_position=None):
        if head_position is None:
            head_position = self.head()
        return head_position in list(self.body)[1:]
