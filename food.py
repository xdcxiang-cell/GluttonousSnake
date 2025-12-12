# -*- coding: utf-8 -*-
"""食物生成与绘制"""
import random
import pygame

from settings import FOOD_STYLE_LIST, SPECIAL_FOOD_TYPES, SCOPE_X, SCOPE_Y, SIZE


class Food:
    def __init__(self):
        self.position = None
        self.score = 0
        self.color = FOOD_STYLE_LIST[0][1]
        self.is_special = False
        self.effect = None
        self.spawn_time = 0

    def spawn(self, snake_body, obstacles=None):
        # 10% 概率生成特殊食物
        self.is_special = random.random() < 0.1
        self.position = self._random_position(snake_body, obstacles)
        if self.is_special:
            special_food = random.choice(SPECIAL_FOOD_TYPES)
            self.score = special_food['score']
            self.color = special_food['color']
            self.effect = special_food['effect']
        else:
            self.score, self.color = random.choice(FOOD_STYLE_LIST)
            self.effect = None

    def _random_position(self, snake_body, obstacles=None):
        obstacles = obstacles or []
        while True:
            food_x = random.randint(SCOPE_X[0], SCOPE_X[1])
            food_y = random.randint(SCOPE_Y[0], SCOPE_Y[1])
            if (food_x, food_y) not in snake_body and (food_x, food_y) not in obstacles:
                return food_x, food_y

    def draw(self, screen):
        if not self.position:
            return
        x, y = self.position
        if self.is_special:
            # 特殊食物绘制为圆形
            pygame.draw.circle(screen, self.color, (x * SIZE + SIZE // 2, y * SIZE + SIZE // 2), SIZE // 2)
        else:
            # 普通食物绘制为正方形
            pygame.draw.rect(screen, self.color, (x * SIZE, y * SIZE, SIZE, SIZE))
