# -*- coding: utf-8 -*-
import pygame
import os
import time
from pygame.locals import QUIT, KEYDOWN, K_ESCAPE, K_UP, K_DOWN, K_LEFT, K_RIGHT, K_RETURN, K_SPACE, K_w, K_a, K_s, K_d

from food import Food
from settings import BGCOLOR, BLACK, DARK, LINE_WIDTH, RED, SCREEN_HEIGHT, SCREEN_WIDTH, SIZE, SCOPE_X, SCOPE_Y
from snake import Snake
from ui import print_text


class SnakeGame:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()  # 初始化音频 mixer
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(u'贪吃蛇')

        self.font_score = pygame.font.SysFont('SimHei', 24)
        self.font_over = pygame.font.SysFont('SimHei', 72)
        self.start_msg = u'按 Enter 开始'
        self.start_font = self.font_score

        # 加载音效
        self._load_sounds()

        self.snake = Snake()
        self.food = Food()
        self.orispeed = 0.5

        self.start = False
        self.game_over = True
        self.pause = False
        self.score = 0
        self.speed = self.orispeed
        self.last_move_time= None
        self.difficulty = 'medium'  # 默认难度
        self.obstacles = []
        self.special_food = None
        self.menu_selected = 0  # 菜单选择项
        self.invincible = False
        self.double_score = False
        self.special_food_timer = 0

        self.food.spawn(self.snake.body)
        self._load_high_score()

    def _load_sounds(self):
        try:
            self.sound_eat = pygame.mixer.Sound(os.path.join('asset', 'shoot.mp3'))
            self.sound_game_over = pygame.mixer.Sound(os.path.join('asset', 'explosion.mp3'))
            self.sound_start = pygame.mixer.Sound(os.path.join('asset', 'main.mp3'))
        except Exception as e:
            print("加载音效失败: {}".format(e))
            self.sound_eat = None
            self.sound_game_over = None
            self.sound_start = None

    def _load_high_score(self):
        try:
            with open('high_score.txt', 'r') as f:
                self.high_score = int(f.read())
        except IOError:
            self.high_score = 0
        except ValueError:
            self.high_score = 0

    def _save_high_score(self):
        if self.score > self.high_score:
            self.high_score = self.score
            with open('high_score.txt', 'w') as f:
                f.write(str(self.high_score))

    def _show_difficulty_menu(self):
        difficulty_options = ['简单', '中等', '困难']
        current_index = difficulty_options.index(self.difficulty if self.difficulty in difficulty_options else '中等')
        
        while True:
            text_width, text_height = self.font_over.size('选择难度')
            print_text(self.screen, self.font_over, (SCREEN_WIDTH - text_width) // 2, (SCREEN_HEIGHT // 2) - 100, '选择难度', RED)
            
            menu_y = SCREEN_HEIGHT // 2
            for i, option in enumerate(difficulty_options):
                color = RED if i == current_index else (255, 255, 255)
                print_text(self.screen, self.font_score, (SCREEN_WIDTH - 200) // 2, menu_y + i * 30, '{}. {}'.format(i+1, option), color)
            
            pygame.display.update()
            
            for event in pygame.event.get():
                if event.type == QUIT:
                    pygame.quit()
                    exit()
                if event.type == KEYDOWN:
                    if event.key in (K_w, K_UP):
                        current_index = (current_index - 1) % 3
                    elif event.key in (K_s, K_DOWN):
                        current_index = (current_index + 1) % 3
                    elif event.key == K_RETURN:
                        self.difficulty = difficulty_options[current_index]
                        self.orispeed = {'简单': 0.7, '中等': 0.5, '困难': 0.3}[self.difficulty]
                        return
                    elif event.key == K_ESCAPE:
                        return
        self.snake.reset()
        self.food.spawn(self.snake.body, self.obstacles)
        self.score = 0
        self.speed = self.orispeed
        self.last_move_time = time.time()
        self.game_over = False
        self.pause = False
        self.obstacles = []
        self.special_food = None
        self.invincible = False
        self.double_score = False
        self.special_food_timer = 0
        self._generate_obstacles()

    def _generate_obstacles(self):
        import random
        # 按难度生成障碍物
        obstacle_count = {'简单': 5, '中等': 10, '困难': 15}[self.difficulty]
        self.obstacles = []
        for _ in range(obstacle_count):
            while True:
                x = random.randint(SCOPE_X[0], SCOPE_X[1])
                y = random.randint(SCOPE_Y[0], SCOPE_Y[1])
                if (x, y) not in self.snake.body and (x, y) != self.food.position:
                    self.obstacles.append((x, y))
                    break

    def run(self):
        while True:
            self._handle_events()
            if not self.pause and not self.game_over and self.start:
                self._update_game_state()
            self._draw()
            pygame.display.update()

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.USEREVENT:
                self.invincible = False
                pygame.time.set_timer(pygame.USEREVENT, 0)  # 取消定时器
            if event.type == KEYDOWN:
                self._handle_keydown(event.key)

    def _handle_keydown(self, key):
        if self.game_over:
            # 游戏结束菜单
            if key in (K_w, K_UP):
                self.menu_selected = (self.menu_selected - 1) % 3
            elif key in (K_s, K_DOWN):
                self.menu_selected = (self.menu_selected + 1) % 3
            elif key == K_RETURN:
                if self.menu_selected == 0:
                    # 重新开始
                    self.start = True
                    self.reset_game()
                    if self.sound_start:
                        self.sound_start.play()
                elif self.menu_selected == 1:
                    # 选择难度
                    self._show_difficulty_menu()
                elif self.menu_selected == 2:
                    # 退出游戏
                    pygame.quit()
                    exit()
        elif not self.start:
            # 初始菜单
            if key == K_RETURN:
                self.start = True
                self.reset_game()
                if self.sound_start:
                    self.sound_start.play()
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
        cur_time = time.time()
        if self.game_over or self.pause:
            return
        if self.last_move_time is None:
            self.last_move_time = cur_time
            return
        if cur_time - self.last_move_time <= self.speed:
            return
        self.last_move_time = cur_time
        self.snake.allow_direction_change()
        next_head = self.snake.next_head()
        # 无敌状态下不碰撞障碍物和自身
        if not self.invincible and (self.snake.hits_wall(next_head) or self.snake.hits_self(next_head) or next_head in self.obstacles):
            self.game_over = True
            self._save_high_score()
            if self.sound_game_over:
                self.sound_game_over.play()
            return
            
        # 处理特殊食物生成
        self.special_food_timer += 1
        if self.special_food is None and self.special_food_timer >= 50:
            self.special_food = Food()
            self.special_food.spawn_special(self.snake.body, self.obstacles)
            self.special_food_timer = 0
            
        # 处理特殊食物碰撞
        if self.special_food and next_head == self.special_food.position:
            if self.special_food.special_type == '加速':
                self.speed = max(0.05, self.speed * 0.8)
            elif self.special_food.special_type == '减速':
                self.speed = min(1.0, self.speed * 1.2)
            elif self.special_food.special_type == '加长':
                # 增加蛇身长度
                for _ in range(2):
                    self.snake.move(grow=True)
            elif self.special_food.special_type == '缩短':
                # 缩短蛇身长度
                if len(self.snake.body) > 3:
                    self.snake.body.pop()
            elif self.special_food.special_type == '双倍分数':
                self.double_score = True
            elif self.special_food.special_type == '无敌':
                self.invincible = True
                pygame.time.set_timer(pygame.USEREVENT, 5000)  # 5秒后取消无敌状态
                
            self.score += self.special_food.score * (2 if self.double_score else 1)
            self.special_food = None
            if self.sound_eat:
                self.sound_eat.play()
                
        # 处理普通食物碰撞
        elif next_head == self.food.position:
            self.score += self.food.score * (2 if self.double_score else 1)
            self.speed = max(0.1, self.orispeed - 0.03 * (self.score // 100))
            self.food.spawn(self.snake.body, self.obstacles)
            if self.sound_eat:
                self.sound_eat.play()
        else:
            self.snake.move(grow=False)

    def _draw(self):
        self.screen.fill(BGCOLOR)
        self._draw_grid()
        if not self.game_over:
            if self.special_food:
                self.special_food.draw(self.screen)
            self._draw_obstacles()
            self.food.draw(self.screen)
        self._draw_snake()
        self._draw_hud()
        self._draw_state_overlays()

    def _draw_grid(self):
        for x in range(SIZE, SCREEN_WIDTH, SIZE):
            pygame.draw.line(self.screen, BLACK, (x, SCOPE_Y[0] * SIZE), (x, SCREEN_HEIGHT), LINE_WIDTH)
        for y in range(SCOPE_Y[0] * SIZE, SCREEN_HEIGHT, SIZE):
            pygame.draw.line(self.screen, BLACK, (0, y), (SCREEN_WIDTH, y), LINE_WIDTH)

    def _draw_obstacles(self):
        for obstacle in self.obstacles:
            pygame.draw.rect(
                self.screen,
                RED,
                (obstacle[0] * SIZE + LINE_WIDTH, obstacle[1] * SIZE + LINE_WIDTH, SIZE - LINE_WIDTH * 2, SIZE - LINE_WIDTH * 2),
            )

    def _draw_snake(self):
        for segment in self.snake.body:
            pygame.draw.rect(
                self.screen,
                DARK,
                (segment[0] * SIZE + LINE_WIDTH, segment[1] * SIZE + LINE_WIDTH, SIZE - LINE_WIDTH * 2, SIZE - LINE_WIDTH * 2),
            )

    def _draw_hud(self):
        print_text(self.screen, self.font_score, 30, 7, u'速度: {}'.format(self.score // 100))
        print_text(self.screen, self.font_score, 450, 7, u'得分: {}'.format(self.score))
        print_text(self.screen, self.font_score, 200, 7, u'难度: {}'.format(self.difficulty))
        
        # 显示特殊状态
        status_text = []
        if self.invincible:
            status_text.append(u'无敌')
        if self.double_score:
            status_text.append(u'双倍分数')
            
        if status_text:
            print_text(self.screen, self.font_score, 300, 7, u'状态: {}'.format(', '.join(status_text)), RED)

    def _draw_state_overlays(self):
        if self.game_over:
            text_width, text_height = self.font_over.size(u'GAME OVER')
            print_text(self.screen, self.font_over, (SCREEN_WIDTH - text_width) // 2, (SCREEN_HEIGHT - text_height) // 2 - 100, u'GAME OVER', RED)
                
            # 显示得分和最高分
            print_text(self.screen, self.font_score, (SCREEN_WIDTH - 200) // 2, (SCREEN_HEIGHT // 2) - 20, u'得分: {}'.format(self.score))
            print_text(self.screen, self.font_score, (SCREEN_WIDTH - 200) // 2, SCREEN_HEIGHT // 2, u'最高分: {}'.format(self.high_score))
                
            # 显示菜单选项
            menu_y = SCREEN_HEIGHT // 2 + 50
            menu_items = [u'1. 开始游戏', u'2. 选择难度', u'3. 退出']
            for i, item in enumerate(menu_items):
                color = RED if i == self.menu_selected else (255, 255, 255)
                print_text(self.screen, self.font_score, (SCREEN_WIDTH - 200) // 2, menu_y + i * 30, item, color)
        elif self.pause:
            pause_text = u'PAUSE'
            width, height = self.font_over.size(pause_text)
            print_text(self.screen, self.font_over, (SCREEN_WIDTH - width) // 2, (SCREEN_HEIGHT - height) // 2, pause_text, RED)
        else:
            text_width, text_height = self.font_over.size(u'贪吃蛇')
            print_text(self.screen, self.font_over, (SCREEN_WIDTH - text_width) // 2, (SCREEN_HEIGHT // 2) - 100, u'贪吃蛇', RED)
                
            menu_y = SCREEN_HEIGHT // 2
            menu_items = [u'1. 开始游戏', u'2. 选择难度', u'3. 退出']
            for i, item in enumerate(menu_items):
                color = RED if i == self.menu_selected else (255, 255, 255)
                print_text(self.screen, self.font_score, (SCREEN_WIDTH - 200) // 2, menu_y + i * 30, item, color)

