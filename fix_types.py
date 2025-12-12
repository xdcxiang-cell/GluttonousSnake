#! /usr/bin/env python
# -*- coding: utf-8 -*-
import re
import os

def remove_type_hints(file_path):
    """移除文件中的Python 3类型提示"""
    with open(file_path, 'r') as f:
        content = f.read()
    
    # 移除函数返回类型提示
    content = re.sub(r'(def \w+\(.*?\)) ->.*?:', r'\1:', content, flags=re.DOTALL)
    
    # 移除函数参数类型提示
    content = re.sub(r'(\w+)\s*:\s*[^,=)]+', r'\1', content)
    
    # 移除变量类型提示
    content = re.sub(r'(\w+)\s*:\s*[^=]+=', r'\1 =', content)
    
    with open(file_path, 'w') as f:
        f.write(content)

# 处理所有Python文件
python_files = ['game.py', 'snake.py', 'food.py', 'ui.py']

for file in python_files:
    if os.path.exists(file):
        print("处理文件: {}".format(file))
        remove_type_hints(file)
        print("已处理: {}".format(file))
    else:
        print("文件不存在: {}".format(file))

print("所有文件处理完成。")
