# -*- coding: utf-8 -*-
import unittest
import pygame
from game import SnakeGame
from snake import Snake
from food import Food

class TestSnakeGame(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.game = SnakeGame()
    
    def test_snake_movement(self):
        snake = Snake()
        initial_body = list(snake.body)
        snake.move(grow=False)
        self.assertEqual(len(snake.body), len(initial_body))
        self.assertEqual(snake.head(), (initial_body[0][0] + snake.direction[0], initial_body[0][1] + snake.direction[1]))
    
    def test_snake_growth(self):
        snake = Snake()
        initial_length = len(snake.body)
        snake.move(grow=True)
        self.assertEqual(len(snake.body), initial_length + 1)
    
    def test_food_spawn(self):
        food = Food()
        snake = Snake()
        food.spawn(snake.body)
        self.assertIsNotNone(food.position)
        self.assertNotIn(food.position, snake.body)
    
    def test_collision_detection(self):
        snake = Snake()
        # 测试撞墙
        snake.body = [(-1, 2)]  # 左上角左侧
        self.assertTrue(snake.hits_wall())
        # 测试撞自己
        snake.body = [(0, 2), (1, 2), (2, 2)]
        self.assertTrue(snake.hits_self((2, 2)))
        # 测试不撞自己
        snake.body = [(0, 2), (1, 2), (2, 2)]
        self.assertFalse(snake.hits_self((0, 2)))
        # 测试不撞墙
        snake.body = [(0, 2)]  # 左上角
        self.assertFalse(snake.hits_wall())
    
    def test_difficulty_settings(self):
        self.game.difficulty = 'easy'
        self.game.reset_game()
        self.assertEqual(self.game.speed, 0.7)
        
        self.game.difficulty = 'medium'
        self.game.reset_game()
        self.assertEqual(self.game.speed, 0.5)
        
        self.game.difficulty = 'hard'
        self.game.reset_game()
        self.assertEqual(self.game.speed, 0.3)
    
    def test_special_food_probability(self):
        food = Food()
        special_count = 0
        total = 1000
        snake = Snake()
        for _ in range(total):
            food.spawn(snake.body)
            if food.is_special:
                special_count += 1
        # 特殊食物概率应该接近10%
        self.assertGreaterEqual(special_count, 50)
        self.assertLessEqual(special_count, 150)

if __name__ == '__main__':
    unittest.main()