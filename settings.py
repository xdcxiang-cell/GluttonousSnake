# -*- coding: utf-8 -*-
"""游戏配置常量"""
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 480
SIZE = 20
LINE_WIDTH = 1

SCOPE_X = (0, SCREEN_WIDTH // SIZE - 1)
SCOPE_Y = (2, SCREEN_HEIGHT // SIZE - 1)

# 普通食物
FOOD_STYLE_LIST = [
    (10, (255, 100, 100)),
    (20, (100, 255, 100)),
    (30, (100, 100, 255)),
]

# 特殊食物
SPECIAL_FOOD_TYPES = [
    {'type': 'speed_up', 'score': 20, 'color': (255, 0, 0), 'effect': 'speed_up'},
    {'type': 'slow_down', 'score': 20, 'color': (0, 0, 255), 'effect': 'slow_down'},
    {'type': 'grow', 'score': 20, 'color': (0, 255, 0), 'effect': 'grow'},
    {'type': 'shrink', 'score': 20, 'color': (255, 255, 0), 'effect': 'shrink'},
    {'type': 'double_score', 'score': 30, 'color': (255, 0, 255), 'effect': 'double_score'},
    {'type': 'invincible', 'score': 50, 'color': (0, 255, 255), 'effect': 'invincible'},
]

LIGHT = (100, 100, 100)
DARK = (200, 200, 200)
BLACK = (0, 0, 0)
RED = (200, 30, 30)
BGCOLOR = (40, 40, 60)

# 音效配置
SOUND_MAIN = 'asset/main.mp3'
SOUND_SHOOT = 'asset/shoot.mp3'
SOUND_EXPLOSION = 'asset/explosion.mp3'
