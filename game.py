# -*- coding: utf-8 -*-
"""贪吃蛇游戏主循环"""
import sys
import time

import pygame
from pygame.locals import KEYDOWN, K_a, K_d, K_DOWN, K_LEFT, K_RETURN, K_RIGHT, K_SPACE, K_UP, K_w, K_s, QUIT

from food import Food
from settings import BGCOLOR, BLACK, DARK, LINE_WIDTH, RED, SCREEN_HEIGHT, SCREEN_WIDTH, SIZE, SCOPE_X, SCOPE_Y, SOUND_MAIN, SOUND_SHOOT, SOUND_EXPLOSION
from snake import Snake
from ui import print_text


class SnakeGame:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption('Snake Game')
        
        # 加载音效
        self.sound_main = pygame.mixer.Sound(SOUND_MAIN)
        self.sound_shoot = pygame.mixer.Sound(SOUND_SHOOT)
        self.sound_explosion = pygame.mixer.Sound(SOUND_EXPLOSION)
        
        # 最高分记录
        self.high_score = self._load_high_score()
        
        # 游戏状态
        self.menu = True
        self.difficulty = 'medium'  # 默认难度

        self.font_score = pygame.font.SysFont(['SimHei', 'Arial', 'sans-serif'], 24)
        self.font_over = pygame.font.Font(None, 72)
        self.start_msg = '按 Enter 开始'
        self.start_font = self.font_score

        self.snake = Snake()
        self.food = Food()
        self.orispeed = 0.5
        self.sound_main.play(-1)
        
        # 特殊效果状态
        self.invincible = False
        self.double_score = False
        self.effect_timers = {}
        
        # 障碍物
        self.obstacles = []

        self.start = False
        self.game_over = False
        self.pause = False
        self.score = 0
        self.speed = self.orispeed
        self.last_move_time = None

        self.food.spawn(self.snake.body)

    def reset_game(self):
        self.snake.reset()
        self.food.spawn(self.snake.body, self.obstacles)
        self.score = 0
        # 根据难度设置初始速度
        if self.difficulty == 'easy':
            self.speed = 0.7
        elif self.difficulty == 'medium':
            self.speed = 0.5
        elif self.difficulty == 'hard':
            self.speed = 0.3
        self.last_move_time = time.time()
        self.game_over = False
        self.pause = False
        # 重置特殊效果
        self.invincible = False
        self.double_score = False
        self.effect_timers = {}
        # 生成障碍物
        self._generate_obstacles()

    def run(self):
        while True:
            self._handle_events()
            self._update_game_state()
            self._draw()
            pygame.display.update()

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == QUIT:
                sys.exit()
            if event.type == KEYDOWN:
                if self.menu:
                    self._handle_menu_keydown(event.key)
                else:
                    self._handle_keydown(event.key)

    def _handle_menu_keydown(self, key):
        if key == K_RETURN:
            self.menu = False
            self.start = True
            self.reset_game()
            self.sound_main.play(-1)
        elif key == K_w or key == K_UP:
            if self.difficulty == 'medium':
                self.difficulty = 'easy'
            elif self.difficulty == 'hard':
                self.difficulty = 'medium'
        elif key == K_s or key == K_DOWN:
            if self.difficulty == 'easy':
                self.difficulty = 'medium'
            elif self.difficulty == 'medium':
                self.difficulty = 'hard'
    
    def _handle_keydown(self, key):
        if key == K_RETURN:
            if self.game_over:
                self.menu = True
                self.start = False
        elif key == K_SPACE and not self.game_over:
            self.pause = not self.pause
        elif key in (K_w, K_UP):
            if self.snake.direction[1] == 0:
                self.snake.set_direction((0, -1))
        elif key in (K_s, K_DOWN):
            if self.snake.direction[1] == 0:
                self.snake.set_direction((0, 1))
        elif key in (K_a, K_LEFT):
            if self.snake.direction[0] == 0:
                self.snake.set_direction((-1, 0))
        elif key in (K_d, K_RIGHT):
            if self.snake.direction[0] == 0:
                self.snake.set_direction((1, 0))

    def _update_game_state(self):
        if self.menu or self.game_over or self.pause:
            return
        cur_time = time.time()
        if self.last_move_time is None:
            self.last_move_time = cur_time
            return
        if cur_time - self.last_move_time <= self.speed:
            return
        self.last_move_time = cur_time
        self.snake.allow_direction_change()
        next_head = self.snake.next_head()
        # 处理特殊效果计时器
        current_time = time.time()
        for effect_type, end_time in list(self.effect_timers.items()):
            if current_time >= end_time:
                self._end_effect(effect_type)
                del self.effect_timers[effect_type]
        # 碰撞检测
        hits_wall = (
            next_head[0] < SCOPE_X[0]
            or next_head[0] > SCOPE_X[1]
            or next_head[1] < SCOPE_Y[0]
            or next_head[1] > SCOPE_Y[1]
        )
        hits_self = next_head in list(self.snake.body)[1:]
        hits_obstacle = next_head in self.obstacles
        if hits_wall or (hits_self and not self.invincible) or (hits_obstacle and not self.invincible):
            self.game_over = True
            self.sound_main.stop()
            self.sound_explosion.play()
            self._save_high_score()
            return
        # 吃食物
        if next_head == (self.food.x, self.food.y):
            self.score += self.food.score
            if self.double_score:
                self.score += self.food.score
            self.snake.move(grow=True)
            self.food.spawn(self.snake.body, self.obstacles)
            self.sound_shoot.play()
            # 应用特殊食物效果
            if self.food.is_special:
                self._apply_effect(self.food.effect)
        else:
            self.snake.move(grow=False)
        # 根据难度动态调整速度
        base_speed = {
            'easy': 0.7,
            'medium': 0.5,
            'hard': 0.3
        }[self.difficulty]
        self.speed = max(0.1, base_speed - 0.03 * (self.score // 100))

    def _load_high_score(self):
        try:
            with open('high_score.txt', 'r') as f:
                return int(f.read())
        except (IOError, ValueError):
            return 0
    
    def _save_high_score(self):
        if self.score > self.high_score:
            self.high_score = self.score
            with open('high_score.txt', 'w') as f:
                f.write(str(self.high_score))
    
    def _apply_effect(self, effect_type):
        current_time = time.time()
        if effect_type == 'speed_up':
            self.speed = max(0.1, self.speed * 0.7)
            self.effect_timers[effect_type] = current_time + 5  # 持续5秒
        elif effect_type == 'slow_down':
            self.speed *= 1.5
            self.effect_timers[effect_type] = current_time + 5  # 持续5秒
        elif effect_type == 'grow':
            # 增长3节
            for _ in range(3):
                self.snake.move(grow=True)
        elif effect_type == 'shrink':
            # 缩短3节（至少保留3节）
            for _ in range(min(3, len(self.snake.body) - 3)):
                self.snake.body.pop()
        elif effect_type == 'double_score':
            self.double_score = True
            self.effect_timers[effect_type] = current_time + 10  # 持续10秒
        elif effect_type == 'invincible':
            self.invincible = True
            self.effect_timers[effect_type] = current_time + 5  # 持续5秒
    
    def _end_effect(self, effect_type):
        if effect_type == 'speed_up' or effect_type == 'slow_down':
            # 恢复基础速度
            base_speed = {
                'easy': 0.7,
                'medium': 0.5,
                'hard': 0.3
            }[self.difficulty]
            self.speed = max(0.1, base_speed - 0.03 * (self.score // 100))
        elif effect_type == 'double_score':
            self.double_score = False
        elif effect_type == 'invincible':
            self.invincible = False
    
    def _generate_obstacles(self):
        import random
        self.obstacles.clear()
        # 根据难度设置障碍物数量
        obstacle_count = {
            'easy': 5,
            'medium': 10,
            'hard': 15
        }[self.difficulty]
        
        # 确保障碍物不会生成在蛇的初始位置
        snake_positions = set(self.snake.body)
        
        for _ in range(obstacle_count):
            while True:
                x = random.randint(SCOPE_X[0], SCOPE_X[1])
                y = random.randint(SCOPE_Y[0], SCOPE_Y[1])
                if (x, y) not in snake_positions:
                    self.obstacles.append((x, y))
                    snake_positions.add((x, y))
                    break
    
    def _draw(self):
        self.screen.fill(BGCOLOR)
        if self.menu:
            # 绘制主菜单
            print_text(self.screen, self.font_over, SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT // 2 - 100, 'Snake Game', RED)
            print_text(self.screen, self.font_score, SCREEN_WIDTH // 2 - 60, SCREEN_HEIGHT // 2, '按 Enter 开始游戏')
            print_text(self.screen, self.font_score, SCREEN_WIDTH // 2 - 50, SCREEN_HEIGHT // 2 + 50, '难度: {}'.format(self.difficulty))
            print_text(self.screen, self.font_score, SCREEN_WIDTH // 2 - 80, SCREEN_HEIGHT // 2 + 100, '使用 W/S 选择难度')
            print_text(self.screen, self.font_score, SCREEN_WIDTH // 2 - 60, SCREEN_HEIGHT - 50, '最高分: {}'.format(self.high_score))
        else:
            self._draw_grid()
            # 绘制障碍物
            for x, y in self.obstacles:
                pygame.draw.rect(self.screen, (100, 100, 100), (x * SIZE, y * SIZE, SIZE, SIZE), 0)
            if not self.game_over:
                self.food.draw(self.screen)
            self._draw_snake()
            # 重写HUD显示
            print_text(self.screen, self.font_score, 10, SIZE // 2, '得分: {}'.format(self.score))
            print_text(self.screen, self.font_score, SCREEN_WIDTH // 2, SIZE // 2, '最高分: {}'.format(self.high_score))
            # 绘制状态覆盖层
            if self.game_over:
                print_text(self.screen, self.font_over, SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2, '游戏结束', RED)
                print_text(self.screen, self.font_score, SCREEN_WIDTH // 2 - 60, SCREEN_HEIGHT // 2 + 50, '按 Enter 返回菜单')
            elif self.pause:
                pause_text = 'PAUSE'
                width, height = self.font_over.size(pause_text)
                print_text(self.screen, self.font_over, (SCREEN_WIDTH - width) // 2, (SCREEN_HEIGHT - height) // 2, pause_text, RED)

    def _draw_grid(self):
        for x in range(SIZE, SCREEN_WIDTH, SIZE):
            pygame.draw.line(self.screen, BLACK, (x, SCOPE_Y[0] * SIZE), (x, SCREEN_HEIGHT), LINE_WIDTH)
        for y in range(SCOPE_Y[0] * SIZE, SCREEN_HEIGHT, SIZE):
            pygame.draw.line(self.screen, BLACK, (0, y), (SCREEN_WIDTH, y), LINE_WIDTH)

    def _draw_snake(self):
        for segment in self.snake:
            pygame.draw.rect(
                self.screen,
                DARK,
                (segment[0] * SIZE + LINE_WIDTH, segment[1] * SIZE + LINE_WIDTH, SIZE - LINE_WIDTH * 2, SIZE - LINE_WIDTH * 2),
            )

    def _draw_hud(self):
        print_text(self.screen, self.font_score, 30, 7, '速度: {}'.format(self.score // 100))
        print_text(self.screen, self.font_score, 450, 7, '得分: {}'.format(self.score))

    def _draw_state_overlays(self):
        if self.game_over:
            if self.start:
                text_width, text_height = self.font_over.size('GAME OVER')
                print_text(self.screen, self.font_over, (SCREEN_WIDTH - text_width) // 2, (SCREEN_HEIGHT - text_height) // 2, 'GAME OVER', RED)
            else:
                swidth, sheight = self.start_font.size(self.start_msg)
                print_text(self.screen, self.start_font, (SCREEN_WIDTH - swidth) // 2, (SCREEN_HEIGHT - sheight) // 2, self.start_msg)
        elif self.pause:
            pause_text = 'PAUSE'
            width, height = self.font_over.size(pause_text)
            print_text(self.screen, self.font_over, (SCREEN_WIDTH - width) // 2, (SCREEN_HEIGHT - height) // 2, pause_text, RED)
