#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test cases for the Snake game"""

import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from game import SnakeGame
from settings import OBSTACLES

def test_high_score_persistence():
    """Test that high score is saved and loaded correctly"""
    # Remove existing high score file if it exists
    if os.path.exists('high_score.txt'):
        os.remove('high_score.txt')
    
    # Create game instance
    game = SnakeGame()
    
    # Check initial high score is 0
    assert game.high_score == 0, "Initial high score should be 0"
    
    # Set a new high score
    game.high_score = 150
    game._save_high_score(game.high_score)
    
    # Create a new game instance to check if high score is loaded
    game2 = SnakeGame()
    assert game2.high_score == 150, "High score should be loaded correctly"
    
    # Clean up
    os.remove('high_score.txt')
    print("✓ High score persistence test passed")

def test_difficulty_settings():
    """Test that difficulty settings are applied correctly"""
    game = SnakeGame()
    
    # Check initial difficulty
    assert game.selected_difficulty == 0.5, "Initial difficulty should be medium (0.5)"
    
    # Test easy difficulty
    game.selected_difficulty_index = 0
    game.selected_difficulty = game.difficulty_speeds[game.selected_difficulty_index]
    assert game.selected_difficulty == 0.6, "Easy difficulty should be 0.6"
    
    # Test hard difficulty
    game.selected_difficulty_index = 2
    game.selected_difficulty = game.difficulty_speeds[game.selected_difficulty_index]
    assert game.selected_difficulty == 0.4, "Hard difficulty should be 0.4"
    
    print("✓ Difficulty settings test passed")

def test_obstacle_count():
    """Test that obstacles are defined correctly"""
    assert len(OBSTACLES) == 25, "There should be 25 obstacles defined"
    print("✓ Obstacle count test passed")

def test_menu_options():
    """Test that menu options are correctly defined"""
    game = SnakeGame()
    
    assert len(game.menu_options) == 3, "There should be 3 menu options"
    assert game.menu_options == ['开始游戏', '难度选择', '退出游戏'], "Menu options are incorrect"
    
    assert len(game.difficulty_options) == 3, "There should be 3 difficulty options"
    assert game.difficulty_options == ['简单', '普通', '困难'], "Difficulty options are incorrect"
    
    print("✓ Menu options test passed")

def run_all_tests():
    """Run all test cases"""
    print("Running Snake game tests...\n")
    
    test_high_score_persistence()
    test_difficulty_settings()
    test_obstacle_count()
    test_menu_options()
    
    print("\n✅ All tests passed!")

if __name__ == '__main__':
    run_all_tests()
