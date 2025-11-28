"""贪吃蛇游戏主循环"""

import sys
import time

import pygame
from pygame.locals import KEYDOWN, K_a, K_d, K_DOWN, K_LEFT, K_RETURN, K_RIGHT, K_SPACE, K_UP, K_w, K_s, QUIT

from food import Food
from settings import BGCOLOR, BLACK, DARK, LINE_WIDTH, RED, SCREEN_HEIGHT, SCREEN_WIDTH, SIZE, SCOPE_Y
from snake import Snake
from ui import print_text


class SnakeGame:
    def __init__(self) -> None:
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption('贪吃蛇')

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
        self.speed = self.orispeed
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
        if self.snake.hits_wall(next_head) or self.snake.hits_self(next_head):
            self.game_over = True
            return
        if next_head == self.food.position:
            self.snake.move(grow=True)
            self.score += self.food.score
            self.speed = max(0.1, self.orispeed - 0.03 * (self.score // 100))
            self.food.spawn(self.snake.body)
        else:
            self.snake.move(grow=False)

    def _draw(self) -> None:
        self.screen.fill(BGCOLOR)
        self._draw_grid()
        if not self.game_over:
            self.food.draw(self.screen)
        self._draw_snake()
        self._draw_hud()
        self._draw_state_overlays()

    def _draw_grid(self) -> None:
        for x in range(SIZE, SCREEN_WIDTH, SIZE):
            pygame.draw.line(self.screen, BLACK, (x, SCOPE_Y[0] * SIZE), (x, SCREEN_HEIGHT), LINE_WIDTH)
        for y in range(SCOPE_Y[0] * SIZE, SCREEN_HEIGHT, SIZE):
            pygame.draw.line(self.screen, BLACK, (0, y), (SCREEN_WIDTH, y), LINE_WIDTH)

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

    def _draw_state_overlays(self) -> None:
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

