import pygame
from .controller import handle_main_menu_click

screen = None
bg_img = None
font_big = None
font_small = None

bgm_started = False
click_sound = None

def init_main_menu(display):
    global screen, bg_img, font_big, font_small, bgm_started, click_sound

    screen = display

    # 배경 이미지 로드
    bg_img = pygame.image.load("ui/assets/images/main_menu_bg.png").convert()
    bg_img = pygame.transform.scale(bg_img, (1280, 720))

    # 폰트
    font_big = pygame.font.SysFont("malgungothic", 38)
    font_small = pygame.font.SysFont("malgungothic", 28)

    # 클릭 사운드
    click_sound = pygame.mixer.Sound("ui/assets/sounds/button_click.mp3")
    click_sound.set_volume(0.7)

    # 배경 음악
    if not bgm_started:
        pygame.mixer.music.load("ui/assets/sounds/main_bgm.mp3")
        pygame.mixer.music.play(-1)
        pygame.mixer.music.set_volume(0.5)
        bgm_started = True


def draw_day_style_button(text, rect, color, hover=False):
    x, y, w, h = rect

    base_color = pygame.Color(color)
    hover_color = pygame.Color(
        max(base_color.r - 20, 0),
        max(base_color.g - 20, 0),
        max(base_color.b - 20, 0)
    )

    pygame.draw.rect(screen, hover_color if hover else base_color, rect, border_radius=18)

    label = font_small.render(text, True, (0, 0, 0))
    screen.blit(label, (x + w // 2 - label.get_width() // 2,
                        y + h // 2 - label.get_height() // 2))


def draw_main_menu():
    mouse_x, mouse_y = pygame.mouse.get_pos()

    # 배경
    screen.blit(bg_img, (0, 0))

    # 버튼들 (달력 스타일의 위치와 크기)
    start_rect = pygame.Rect(567, 370, 145, 80)
    quit_rect  = pygame.Rect(567, 510, 145, 80)

    start_hover = start_rect.collidepoint(mouse_x, mouse_y)
    quit_hover = quit_rect.collidepoint(mouse_x, mouse_y)

    draw_day_style_button("과제 시작", start_rect, "#ff5c5c", start_hover)
    draw_day_style_button("과제 미루기", quit_rect, "#b9ff9d", quit_hover)

    
