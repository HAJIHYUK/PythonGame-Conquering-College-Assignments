# ui/screens/stage_select/view.py
import pygame
import json, os
from ui.screens.stage_select.controller import STAGE_BUTTONS

screen = None
font = None
bg_img = None

shop_btn = None
relic_btn = None
shop_btn_scaled = None
relic_btn_scaled = None

def init_stage_select(display):
    global screen, font, bg_img
    global shop_btn, relic_btn, shop_btn_scaled, relic_btn_scaled

    screen = display
    font = pygame.font.SysFont("malgungothic", 28)

    # 배경 이미지
    try:
        bg_img = pygame.image.load("ui/assets/images/stage_bg.png").convert()
        bg_img = pygame.transform.scale(bg_img, (1280, 720))
    except:
        bg_img = None

    # 버튼 이미지 불러오기 (예외 처리 추가)
    try:
        shop_btn = pygame.image.load("ui/assets/images/shop_btn.png").convert_alpha()
        relic_btn = pygame.image.load("ui/assets/images/relic_btn.png").convert_alpha()
        shop_btn_scaled = pygame.transform.scale(shop_btn, (80, 80))
        relic_btn_scaled = pygame.transform.scale(relic_btn, (80, 80))
    except FileNotFoundError:
        shop_btn_scaled = None
        relic_btn_scaled = None


def draw_player_info(stage_controller):
    if not stage_controller: return

    p_stat = stage_controller.get_player_status()
    hp = p_stat.get('hp', 100)
    max_hp = p_stat.get('max_hp', 100)
    gold = p_stat.get('gold', 0)

    # 배경 박스 (반투명)으로 가독성 향상
    box_x, box_y = 20, 12
    box_w, box_h = 320, 80
    s = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
    s.fill((0, 0, 0, 150))
    screen.blit(s, (box_x, box_y))

    # 그림자 + 텍스트 렌더링 (HP)
    hp_label = f"HP {hp}/{max_hp}"
    hp_shadow = font.render(hp_label, True, (0, 0, 0))
    hp_text = font.render(hp_label, True, (255, 220, 220))
    screen.blit(hp_shadow, (box_x + 11, box_y + 11))
    screen.blit(hp_text, (box_x + 10, box_y + 10))

    # 그림자 + 텍스트 렌더링 (골드)
    gold_label = f"골드 {gold}"
    gold_shadow = font.render(gold_label, True, (0, 0, 0))
    gold_text = font.render(gold_label, True, (255, 230, 100))
    screen.blit(gold_shadow, (box_x + 11, box_y + 41))
    screen.blit(gold_text, (box_x + 10, box_y + 40))


def draw_top_buttons():
    relic_rect = pygame.Rect(1030, 15, 80, 80)
    shop_rect  = pygame.Rect(1130, 15, 80, 80)

    if relic_btn_scaled:
        screen.blit(relic_btn_scaled, relic_rect.topleft)
    else:
        pygame.draw.rect(screen, (100, 100, 200), relic_rect) # 대체 박스

    if shop_btn_scaled:
        screen.blit(shop_btn_scaled, shop_rect.topleft)
    else:
        pygame.draw.rect(screen, (200, 100, 100), shop_rect) # 대체 박스

    return relic_rect, shop_rect


def draw_stage_select(stage_controller=None):
    if bg_img:
        screen.blit(bg_img, (0, 0))
    else:
        screen.fill((30, 30, 30))

    draw_player_info(stage_controller)
    draw_top_buttons()
    draw_stage_buttons(stage_controller)

def draw_stage_buttons(stage_controller):
    STAGE_BUTTONS.clear()

    start_x = 180
    start_y = 200
    w, h = 160, 80
    gap_x = 190
    gap_y = 100

    # 현재 진행 중인 라운드 확인
    current_round = 1
    # 1) 우선 메모리상의 stage_controller를 사용
    if stage_controller and stage_controller.stage_manager:
        try:
            current_round = int(stage_controller.stage_manager.current_round)
        except Exception:
            current_round = 1
    # 2) 만약 세이브 파일이 존재하면 그 값을 우선 반영 (개발용으로 세이브를 직접 변경한 경우 반영되도록)
    try:
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        save_path = os.path.join(base_dir, 'data', 'stage_save.json')
        if os.path.isfile(save_path):
            with open(save_path, 'r', encoding='utf-8') as f:
                sdata = json.load(f)
            sround = sdata.get('stage', {}).get('current_round')
            if isinstance(sround, int) and sround > current_round:
                current_round = sround
    except Exception:
        pass

    for i in range(10):
        stage_num = i + 1
        row = i // 5
        col = i % 5

        x = start_x + col * gap_x
        y = start_y + row * gap_y

        rect = pygame.Rect(x, y, w, h)
        STAGE_BUTTONS.append(rect)

        # 버튼 색상 결정
        if stage_num < current_round:
            # 이미 깬 스테이지 (회색, 어둡게)
            color = (100, 100, 100)
            text_color = (50, 50, 50)
        elif stage_num == current_round:
            # 현재 도전할 스테이지 (밝은 파랑, 강조)
            color = (100, 200, 255)
            text_color = (0, 0, 0)
        else:
            # 잠긴 스테이지 (어두운 회색)
            color = (50, 50, 50)
            text_color = (100, 100, 100)

        pygame.draw.rect(screen, color, rect, border_radius=10)
        
        # 테두리 (현재 스테이지는 두껍게)
        if stage_num == current_round:
            pygame.draw.rect(screen, (255, 255, 255), rect, 3, border_radius=10)

        # 스테이지 레이블을 '과제 N' 형식으로 변경
        label = font.render(f"과제 {stage_num}", True, text_color)
        screen.blit(label, (x + w//2 - label.get_width()//2,
                            y + h//2 - label.get_height()//2))