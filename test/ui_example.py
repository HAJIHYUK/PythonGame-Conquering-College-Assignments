# test/ui_example.py
import sys
import os
import pygame

# 프로젝트 루트 경로 설정 (모듈 import를 위해)
current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(current_dir)
sys.path.append(root_dir)

# 백엔드 컨트롤러 Import
from stage.controller.stage_controller import StageController

# --- Pygame 초기화 ---
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("상점 UI 예제 (백엔드 연동)")
clock = pygame.time.Clock()
font = pygame.font.SysFont("malgungothic", 24) # 한글 폰트

# 색상 정의
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
RED = (200, 50, 50)
BLUE = (50, 50, 200)
GREEN = (50, 200, 50)

# --- [1] 백엔드 컨트롤러 준비 ---
stage_ctrl = StageController()
stage_ctrl.start_game()
# 테스트를 위해 돈을 넉넉히 줍니다.
stage_ctrl.player.gold = 500
# 테스트를 위해 체력을 좀 깎아놓습니다.
stage_ctrl.player.hp = 50

# 메시지 출력용 변수
message = "상점에 오신 것을 환영합니다!"

# --- 버튼 클래스 (간단 구현) ---
class Button:
    def __init__(self, x, y, w, h, text, color, callback):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color
        self.callback = callback

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect)
        pygame.draw.rect(surface, BLACK, self.rect, 2) # 테두리
        
        txt_surf = font.render(self.text, True, BLACK)
        text_rect = txt_surf.get_rect(center=self.rect.center)
        surface.blit(txt_surf, text_rect)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.callback()

# --- 버튼 콜백 함수들 (컨트롤러 호출) ---
def buy_potion():
    global message
    # 컨트롤러 함수 호출!
    msg = stage_ctrl.buy_potion()
    message = f"[포션] {msg}"

def upgrade_card():
    global message
    # 덱 리스트를 가져와서 첫 번째 카드를 강화한다고 가정
    deck = stage_ctrl.get_deck_list()
    if deck:
        target_id = deck[0]['instance_id']
        target_name = deck[0]['name']
        
        # 컨트롤러 함수 호출!
        msg = stage_ctrl.upgrade_card(target_id)
        message = f"[{target_name}] {msg}"
    else:
        message = "강화할 카드가 없습니다."

# 버튼 생성
buttons = [
    Button(50, 300, 200, 50, "포션 구매 (30G)", RED, buy_potion),
    Button(300, 300, 250, 50, "첫번째 카드 강화 (50G)", BLUE, upgrade_card)
]

# --- 메인 루프 ---
running = True
while running:
    # 1. 이벤트 처리
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        for btn in buttons:
            btn.handle_event(event)

    # 2. 화면 그리기
    screen.fill(WHITE)

    # [정보 표시] 컨트롤러에서 최신 데이터 가져오기
    p_stat = stage_ctrl.get_player_status()
    
    # 텍스트 렌더링
    info_texts = [
        f"플레이어 골드: {p_stat['gold']} G",
        f"플레이어 체력: {p_stat['hp']} / {p_stat['max_hp']}",
        f"시스템 메시지: {message}"
    ]
    
    for i, text in enumerate(info_texts):
        surf = font.render(text, True, BLACK)
        screen.blit(surf, (50, 50 + i * 40))

    # 덱 정보 표시 (강화 확인용)
    deck = stage_ctrl.get_deck_list()
    if deck:
        first_card = deck[0]
        card_info = f"첫번째 카드: {first_card['name']} (공격력: {first_card['power']}, 강화: {first_card['modifier']:.2f}배)"
        surf = font.render(card_info, True, GREEN)
        screen.blit(surf, (50, 200))

    # 버튼 그리기
    for btn in buttons:
        btn.draw(screen)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
