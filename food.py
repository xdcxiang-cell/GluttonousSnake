# -*- coding: utf-8 -*-
"""食物生成与绘制"""

import random
from typing import Tuple

import pygame

from settings import FOOD_STYLE_LIST, SCOPE_X, SCOPE_Y, SIZE

Position = Tuple[int, int]


class Food:
    def __init__(self) -> None:
        self.position: Position | None = None
        self.score: int = 0
        self.color: Tuple[int, int, int] = FOOD_STYLE_LIST[0][1]

    def spawn(self, snake_body) -> None:
        self.position = self._random_position(snake_body)
        self.score, self.color = random.choice(FOOD_STYLE_LIST)

    def _random_position(self, snake_body) -> Position:
        while True:
            food_x = random.randint(SCOPE_X[0], SCOPE_X[1])
            food_y = random.randint(SCOPE_Y[0], SCOPE_Y[1])
            if (food_x, food_y) not in snake_body:
                return food_x, food_y

    def draw(self, screen) -> None:
        if not self.position:
            return
        x, y = self.position
        pygame.draw.rect(screen, self.color, (x * SIZE, y * SIZE, SIZE, SIZE), 0)

