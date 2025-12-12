"""游戏功能测试"""

import unittest
from unittest.mock import Mock, patch
import pygame

from game import SnakeGame
from snake import Snake
from food import Food


class TestSnakeGame(unittest.TestCase):
    """测试贪吃蛇游戏"""
    
    def setUp(self):
        """设置测试环境"""
        pygame.init()
        pygame.mixer.init()
        self.game = SnakeGame()
        
    def test_snake_initialization(self):
        """测试蛇的初始化"""
        snake = Snake()
        self.assertEqual(len(snake.body), 3)
        self.assertEqual(snake.direction, (1, 0))
        
    def test_snake_movement(self):
        """测试蛇的移动"""
        snake = Snake()
        initial_length = len(snake.body)
        snake.move(grow=False)
        self.assertEqual(len(snake.body), initial_length)
        
        snake.move(grow=True)
        self.assertEqual(len(snake.body), initial_length + 1)
        
    def test_snake_collision(self):
        """测试蛇的碰撞检测"""
        snake = Snake()
        snake.body = [(0, 0), (1, 0), (2, 0)]
        snake.direction = (-1, 0)
        
        # 测试撞墙
        self.assertTrue(snake.hits_wall())
        
        # 测试撞自己
        snake.body = [(0, 0), (1, 0), (0, 0)]
        snake.direction = (0, 1)
        self.assertTrue(snake.hits_self((0, 1)))
        
    def test_food_spawning(self):
        """测试食物生成"""
        food = Food()
        snake_body = [(0, 0), (1, 0), (2, 0)]
        food.spawn(snake_body)
        self.assertNotIn(food.position, snake_body)
        
    def test_special_food(self):
        """测试特殊食物"""
        food = Food()
        food.spawn_special([])
        self.assertIsNotNone(food.special_type)
        self.assertIn(food.special_type, ['加速', '减速', '加长', '缩短', '双倍分数', '无敌'])
        
    def test_difficulty_selection(self):
        """测试难度选择"""
        game = SnakeGame()
        game.difficulty = '简单'
        self.assertEqual(game.orispeed, 0.7)
        
        game.difficulty = '中等'
        self.assertEqual(game.orispeed, 0.5)
        
        game.difficulty = '困难'
        self.assertEqual(game.orispeed, 0.3)
        
    def test_high_score_persistence(self):
        """测试最高分持久化"""
        game = SnakeGame()
        game.score = 1000
        game.high_score = 500
        game._save_high_score()
        
        # 重新加载测试
        new_game = SnakeGame()
        self.assertEqual(new_game.high_score, 1000)


if __name__ == '__main__':
    unittest.main()