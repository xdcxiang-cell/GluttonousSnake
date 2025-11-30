# -*- coding: utf-8 -*-
"""蛇的实体逻辑"""

from collections import deque
from typing import Iterable, Tuple

from settings import SCOPE_X, SCOPE_Y

Position = Tuple[int, int]


class Snake:
    """管理蛇身位置与方向"""

    def __init__(self) -> None:
        self.body: deque[Position] = deque()
        self.direction: Position = (1, 0)
        self._direction_unlocked = True
        self.reset()

    def reset(self) -> None:
        self.body.clear()
        self.body.append((2, SCOPE_Y[0]))
        self.body.append((1, SCOPE_Y[0]))
        self.body.append((0, SCOPE_Y[0]))
        self.direction = (1, 0)
        self._direction_unlocked = True

    def head(self) -> Position:
        return self.body[0]

    def allow_direction_change(self) -> None:
        self._direction_unlocked = True

    def set_direction(self, new_direction: Position) -> None:
        if not self._direction_unlocked:
            return
        if (new_direction[0] and self.direction[0]) or (new_direction[1] and self.direction[1]):
            return
        self.direction = new_direction
        self._direction_unlocked = False

    def next_head(self) -> Position:
        return self.body[0][0] + self.direction[0], self.body[0][1] + self.direction[1]

    def move(self, grow: bool) -> None:
        self.body.appendleft(self.next_head())
        if not grow:
            self.body.pop()

    def hits_wall(self, position: Position | None = None) -> bool:
        pos = position or self.next_head()
        return not (SCOPE_X[0] <= pos[0] <= SCOPE_X[1] and SCOPE_Y[0] <= pos[1] <= SCOPE_Y[1])

    def hits_self(self, position: Position | None = None) -> bool:
        pos = position or self.next_head()
        return pos in list(self.body)

    def occupies(self, position: Position) -> bool:
        return position in self.body

    def __iter__(self) -> Iterable[Position]:
        return iter(self.body)

