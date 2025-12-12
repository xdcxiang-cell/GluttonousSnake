# -*- coding: utf-8 -*-
"""界面绘制辅助"""

def print_text(screen, font, x, y, text, fcolor=(255, 255, 255)):
    img_text = font.render(text, True, fcolor)
    screen.blit(img_text, (x, y))

