# -*- coding: utf-8 -*-
"""贪吃蛇游戏主循环"""

import sys
import time

import pygame
from pygame.locals import KEYDOWN, K_a, K_d, K_DOWN, K_LEFT, K_RETURN, K_RIGHT, K_SPACE, K_UP, K_w, K_s, QUIT

from food import Food
from settings import BGCOLOR, BLACK, DARK, LINE_WIDTH, RED, SCREEN_HEIGHT, SCREEN_WIDTH, SIZE, SCOPE_Y, OBSTACLES
from snake import Snake
from ui import print_text


class SnakeGame:
    def __init__(self) -> None:
        pygame.init()
        pygame.mixer.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption('贪吃蛇')
        # Load sound effects
        self.main_sound = pygame.mixer.Sound('asset/main.mp3')
        self.shoot_sound = pygame.mixer.Sound('asset/shoot.mp3')
        self.explosion_sound = pygame.mixer.Sound('asset/explosion.mp3')
        # Play main sound in a loop
        self.main_sound.play(-1)
        # Initialize high score
        self.high_score = self._load_high_score()
        # Menu state
        self.menu_active = True
        self.menu_options = ['开始游戏', '难度选择', '退出游戏']
        self.selected_menu_index = 0
        self.menu_font = pygame.font.SysFont('SimHei', 48)
        self.submenu_active = False
        self.difficulty_options = ['简单', '普通', '困难']
        self.selected_difficulty_index = 1
        self.difficulty_speeds = [0.6, 0.5, 0.4]
        self.selected_difficulty = self.difficulty_speeds[self.selected_difficulty_index]

        self.font_score = pygame.font.SysFont('SimHei', 24)
        self.font_over = pygame.font.Font(None, 72)
        self.start_msg = '按 Enter 开始'
        self.start_font = self.font_score

        self.snake = Snake()
        self.food = Food()
        self.orispeed = 0.5

        self.start = False
        self.game_over = True
        self.pause = False
        self.score = 0
        self.speed = self.orispeed
        self.last_move_time: float | None = None

        self.food.spawn(self.snake.body)

    def reset_game(self) -> None:
        self.snake.reset()
        self.food.spawn(self.snake.body)
        self.score = 0
        self.speed = self.selected_difficulty
        self.last_move_time = time.time()
        self.game_over = False
        self.pause = False

    def run(self) -> None:
        while True:
            self._handle_events()
            self._update_game_state()
            self._draw()
            pygame.display.update()

    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == QUIT:
                sys.exit()
            if event.type == KEYDOWN:
                self._handle_keydown(event.key)

    def _handle_keydown(self, key: int) -> None:
        if self.menu_active:
            if key in (K_w, K_UP):
                self.selected_menu_index = (self.selected_menu_index - 1) % len(self.menu_options)
            elif key in (K_s, K_DOWN):
                self.selected_menu_index = (self.selected_menu_index + 1) % len(self.menu_options)
            elif key == K_RETURN:
                if self.selected_menu_index == 0:
                    self.menu_active = False
                    self.start = True
                    self.reset_game()
                elif self.selected_menu_index == 1:
                    self.submenu_active = True
                elif self.selected_menu_index == 2:
                    sys.exit()
        elif self.submenu_active:
            if key in (K_w, K_UP):
                self.selected_difficulty_index = (self.selected_difficulty_index - 1) % len(self.difficulty_options)
                self.selected_difficulty = self.difficulty_speeds[self.selected_difficulty_index]
            elif key in (K_s, K_DOWN):
                self.selected_difficulty_index = (self.selected_difficulty_index + 1) % len(self.difficulty_options)
                self.selected_difficulty = self.difficulty_speeds[self.selected_difficulty_index]
            elif key == K_RETURN:
                self.submenu_active = False
                self.menu_active = True
            elif key == K_ESCAPE:
                self.submenu_active = False
                self.menu_active = True
        else:
            if key == K_RETURN:
                if self.game_over:
                    self.start = True
                    self.reset_game()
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
            elif key == K_ESCAPE:
                self.menu_active = True

    def _update_game_state(self) -> None:
        if self.game_over or self.pause:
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
        if self.snake.hits_wall(next_head) or self.snake.hits_self(next_head) or next_head in OBSTACLES:
            self.game_over = True
            self.explosion_sound.play()
            return
        if next_head == self.food.position:
            self.snake.move(grow=True)
            self.score += self.food.score
            self.speed = max(0.1, self.orispeed - 0.03 * (self.score // 100))
            self.food.spawn(self.snake.body)
            self.shoot_sound.play()
        else:
            self.snake.move(grow=False)

    def _draw(self) -> None:
        self.screen.fill(BGCOLOR)
        if self.menu_active:
            self._draw_menu()
        elif self.submenu_active:
            self._draw_difficulty_menu()
        else:
            self._draw_grid()
            if not self.game_over:
                self.food.draw(self.screen)
            self._draw_snake()
            self._draw_hud()
            self._draw_state_overlays()
    def _draw_menu(self) -> None:
        # Draw menu title
        title_font = pygame.font.SysFont('SimHei', 72)
        title_text = '贪吃蛇游戏'
        title_width, title_height = title_font.size(title_text)
        print_text(self.screen, title_font, (SCREEN_WIDTH - title_width) // 2, SCREEN_HEIGHT // 4, title_text)
        # Draw menu options
        for i, option in enumerate(self.menu_options):
            color = RED if i == self.selected_menu_index else (255, 255, 255)
            option_width, option_height = self.menu_font.size(option)
            print_text(self.screen, self.menu_font, (SCREEN_WIDTH - option_width) // 2, SCREEN_HEIGHT // 2 + i * 60, option, color)
    def _draw_difficulty_menu(self) -> None:
        # Draw difficulty menu title
        title_font = pygame.font.SysFont('SimHei', 72)
        title_text = '难度选择'
        title_width, title_height = title_font.size(title_text)
        print_text(self.screen, title_font, (SCREEN_WIDTH - title_width) // 2, SCREEN_HEIGHT // 4, title_text)
        # Draw difficulty options
        for i, option in enumerate(self.difficulty_options):
            color = RED if i == self.selected_difficulty_index else (255, 255, 255)
            option_width, option_height = self.menu_font.size(option)
            print_text(self.screen, self.menu_font, (SCREEN_WIDTH - option_width) // 2, SCREEN_HEIGHT // 2 + i * 60, option, color)

    def _draw_grid(self) -> None:
        for x in range(SIZE, SCREEN_WIDTH, SIZE):
            pygame.draw.line(self.screen, BLACK, (x, SCOPE_Y[0] * SIZE), (x, SCREEN_HEIGHT), LINE_WIDTH)
        for y in range(SCOPE_Y[0] * SIZE, SCREEN_HEIGHT, SIZE):
            pygame.draw.line(self.screen, BLACK, (0, y), (SCREEN_WIDTH, y), LINE_WIDTH)
        # Draw obstacles
        for obs in OBSTACLES:
            pygame.draw.rect(
                self.screen,
                (100, 100, 255),
                (obs[0] * SIZE + LINE_WIDTH, obs[1] * SIZE + LINE_WIDTH, SIZE - LINE_WIDTH * 2, SIZE - LINE_WIDTH * 2),
            )

    def _draw_snake(self) -> None:
        for segment in self.snake:
            pygame.draw.rect(
                self.screen,
                DARK,
                (segment[0] * SIZE + LINE_WIDTH, segment[1] * SIZE + LINE_WIDTH, SIZE - LINE_WIDTH * 2, SIZE - LINE_WIDTH * 2),
            )

    def _draw_hud(self) -> None:
        print_text(self.screen, self.font_score, 30, 7, f'速度: {self.score // 100}')
        print_text(self.screen, self.font_score, 450, 7, f'得分: {self.score}')

    def _load_high_score(self) -> int:
        try:
            with open('high_score.txt', 'r') as f:
                return int(f.read())
        except FileNotFoundError:
            return 0
    def _save_high_score(self, score: int) -> None:
        with open('high_score.txt', 'w') as f:
            f.write(str(score))
    def _draw_state_overlays(self) -> None:
        if self.game_over:
            if self.start:
                text_width, text_height = self.font_over.size('GAME OVER')
                print_text(self.screen, self.font_over, (SCREEN_WIDTH - text_width) // 2, (SCREEN_HEIGHT - text_height) // 2 - 80, 'GAME OVER', RED)
                # Update high score if current score is higher
                if self.score > self.high_score:
                    self.high_score = self.score
                    self._save_high_score(self.high_score)
                # Display scores
                print_text(self.screen, self.font_score, 30, 7, f'最高分: {self.high_score}')
                print_text(self.screen, self.font_score, 450, 7, f'得分: {self.score}')
                # Display post-game options
                print_text(self.screen, self.font_score, (SCREEN_WIDTH - self.font_score.size('按 Enter 再来一次')[0]) // 2, (SCREEN_HEIGHT + text_height) // 2, '按 Enter 再来一次')
                print_text(self.screen, self.font_score, (SCREEN_WIDTH - self.font_score.size('按 ESC 返回菜单')[0]) // 2, (SCREEN_HEIGHT + text_height) // 2 + 40, '按 ESC 返回菜单')
                print_text(self.screen, self.font_score, (SCREEN_WIDTH - self.font_score.size('按 Q 退出游戏')[0]) // 2, (SCREEN_HEIGHT + text_height) // 2 + 80, '按 Q 退出游戏')
            else:
                swidth, sheight = self.start_font.size(self.start_msg)
                print_text(self.screen, self.start_font, (SCREEN_WIDTH - swidth) // 2, (SCREEN_HEIGHT - sheight) // 2, self.start_msg)
        elif self.pause:
            pause_text = 'PAUSE'
            width, height = self.font_over.size(pause_text)
            print_text(self.screen, self.font_over, (SCREEN_WIDTH - width) // 2, (SCREEN_HEIGHT - height) // 2, pause_text, RED)

