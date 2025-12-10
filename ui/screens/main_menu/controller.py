import pygame
from ui.core.screen_manager import set_screen

def handle_main_menu_click(x, y):
    # Start Button
    if 567 <= x <= 712 and 370 <= y <= 450:
        pygame.mixer.Sound("ui/assets/sounds/button_click.mp3").play()
        return "START"   # 🚀 set_screen 하지 말고 main.py에게 전달

    # Quit Button
    if 567 <= x <= 712 and 510 <= y <= 590:
        pygame.mixer.Sound("ui/assets/sounds/button_click.mp3").play()
        return "QUIT"
