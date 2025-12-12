# -*- coding: utf-8 -*-
import random
from typing import Tuple
from settings import *

Position = Tuple[int, int]


class Food(object):
    def __init__(self):
        self.position = None
        self.score = 0
        self.color = FOOD_STYLE_LIST[0][1]
        self.special_type = None

    def spawn(self, snake_body, obstacles=None):
        self.position = self._random_position(snake_body, obstacles)
        self.score, self.color = random.choice(FOOD_STYLE_LIST)
        self.special_type = None  # 默认生成普通食物

    def spawn_special(self, snake_body, obstacles=None):
        self.position = self._random_position(snake_body, obstacles)
        special_types = [
            ('加速', (255, 0, 0), 10),
            ('减速', (0, 255, 0), 10),
            ('加长', (0, 0, 255), 10),
            ('缩短', (255, 255, 0), 10),
            ('双倍分数', (255, 0, 255), 20),
            ('无敌', (0, 255, 255), 10)
        ]
        self.special_type, self.color, self.score = random.choice(special_types)

    def _random_position(self, snake_body, obstacles=None):
        obstacles = obstacles or []
        while True:
            food_x = random.randint(SCOPE_X[0], SCOPE_X[1])
            food_y = random.randint(SCOPE_Y[0], SCOPE_Y[1])
            if (food_x, food_y) not in snake_body and (food_x, food_y) not in obstacles:
                return (food_x, food_y)

    def draw(self, screen):
        if not self.position:
            return
        x, y = self.position
        pygame.draw.rect(screen, self.color, (x * SIZE, y * SIZE, SIZE, SIZE), 0)
        
        # 如果是特殊食物，绘制文字标识
        if self.special_type:
            font = pygame.font.SysFont('SimHei', 12)
            text_surface = font.render(self.special_type, True, (255, 255, 255))
            screen.blit(text_surface, (x * SIZE + 5, y * SIZE + 5))

