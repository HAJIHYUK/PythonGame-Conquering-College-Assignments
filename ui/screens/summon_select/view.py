# ui/screens/summon_select/view.py

import pygame
import os

# 색상 상수
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (50, 50, 50)
BLUE = (70, 130, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)

# 전역 상태
screen = None
font_large = None
font_small = None
selected_key = "STUDENT_A" # UI에 표시할 현재 선택된 키
image_cache = {}  # 이미지 캐시

# -----------------------------
# 초기화
# -----------------------------
def init_summon_select_screen(display_screen):
    global screen, font_large, font_small
    screen = display_screen
    
    pygame.font.init()
    font_large = pygame.font.SysFont("malgungothic", 36, bold=True)
    font_small = pygame.font.SysFont("malgungothic", 20)


# -----------------------------
# 캐릭터 정보 정의 (summon_system.py의 SUMMON_CHRS 참조)
# -----------------------------
SUMMON_DEFS = {
    "STUDENT_A": {
        "name": "학우 A (공격형)",
        "desc": "무작위 적에게 10 피해를 입힙니다.",
        "color": (255, 100, 100), # RED
        "icon": "student_a_face.png"
    },
    "STUDENT_B": {
        "name": "학우 B (지원형)",
        "desc": "플레이어에게 힘 버프, 적에게 취약 디버프를 부여합니다.",
        "color": (70, 130, 255), # BLUE
        "icon": "student_b_face.png"
    },
    "STUDENT_C": {
        "name": "학우 C (방어형)",
        "desc": "플레이어에게 방어도를 부여합니다.",
        "color": (150, 255, 150),# LIGHT GREEN
        "icon": "student_c_face.png"
    }
}


# -----------------------------
# 캐릭터 카드 그리기 헬퍼
# -----------------------------
def load_character_image(icon_name):
    """이미지를 캐시에서 로드하거나 캐시에 저장합니다."""
    if icon_name in image_cache:
        return image_cache[icon_name]
    
    image_path = os.path.join(os.path.dirname(__file__), '../../assets/images', icon_name)
    try:
        img = pygame.image.load(image_path)
        # 이미지를 160x160으로 리사이즈
        img = pygame.transform.scale(img, (160, 160))
        image_cache[icon_name] = img
        return img
    except Exception as e:
        print(f"이미지 로드 실패: {image_path} - {e}")
        return None


def draw_character_card(x, y, key, is_selected):
    char_info = SUMMON_DEFS.get(key, {})
    width, height = 320, 450  # ⭐️ 카드 크기 확장 (300x400 -> 320x450)
    
    rect = pygame.Rect(x, y, width, height)
    
    # 배경 및 하이라이트
    fill_color = GRAY if not is_selected else (20, 40, 60)
    border_color = WHITE if not is_selected else (255, 255, 0)
    
    pygame.draw.rect(screen, fill_color, rect, border_radius=15)
    pygame.draw.rect(screen, border_color, rect, 5, border_radius=15)

    # 이름
    name_surf = font_large.render(char_info.get("name", "N/A"), True, border_color)
    screen.blit(name_surf, (x + width // 2 - name_surf.get_width() // 2, y + 40))

    # 설명 영역(박스 안에 들어가도록)
    info_w = width - 20
    info_h = 120  # ⭐️ 설명창 높이 확장 (90 -> 120)
    info_x = x + 10
    info_y = y + height - info_h - 15  # 하단 여백 약간 추가
    info_bg = pygame.Surface((info_w, info_h), pygame.SRCALPHA)
    info_bg.fill((0, 0, 0, 140))
    pygame.draw.rect(info_bg, (255, 255, 255), (0, 0, info_w, info_h), 2, border_radius=8)
    screen.blit(info_bg, (info_x, info_y))

    desc_lines = []
    raw_desc = char_info.get("desc", "")
    # 간단한 줄바꿈: 길면 두 줄로
    words = raw_desc.split(' ')
    line = ''
    for w in words:
        test = (line + ' ' + w).strip()
        if font_small.size(test)[0] > info_w - 20:
            desc_lines.append(line)
            line = w
        else:
            line = test
    if line:
        desc_lines.append(line)

    for li, l in enumerate(desc_lines[:4]): # ⭐️ 최대 4줄까지 표시 가능하도록 변경
        desc_surf = font_small.render(l, True, WHITE)
        screen.blit(desc_surf, (info_x + 10, info_y + 10 + li * (font_small.get_height() + 4)))

    # 이미지 로드 및 표시
    icon_name = char_info.get("icon", "")
    img = load_character_image(icon_name)
    if img:
        # 이미지를 카드의 정확한 중앙에 배치 (y 좌표 조정)
        # 카드 상단 ~ 설명창 상단 사이의 공간 활용
        center_y = (y + 40 + name_surf.get_height() + info_y) // 2
        img_rect = img.get_rect(center=(x + width // 2, center_y))
        screen.blit(img, img_rect)
    else:
        # 이미지 로드 실패 시 원형으로 대체
        center_y = (y + 40 + name_surf.get_height() + info_y) // 2
        pygame.draw.circle(screen, char_info.get("color", BLACK), (x + width // 2, center_y), 70)
    
    # '선택됨' 텍스트 (설명 박스 내 하단에 표시)
    if is_selected:
        selected_surf = font_small.render("◀ 현재 선택됨 ▶", True, (255, 255, 0))
        sel_x = info_x + info_w // 2 - selected_surf.get_width() // 2
        sel_y = info_y + info_h - selected_surf.get_height() - 8
        screen.blit(selected_surf, (sel_x, sel_y))
        
    return rect


# -----------------------------
# 전체 소환수 선택 화면 그리기 (메인에서 호출)
# -----------------------------
def draw_summon_select_screen(current_stage_select_key=None):
    global screen, selected_key
    
    if current_stage_select_key:
        selected_key = current_stage_select_key
        
    screen.fill(BLACK)
    
    # 1. 타이틀
    title_surf = font_large.render("보조 캐릭터를 선택하세요 (이번 게임 유지)", True, WHITE)
    screen.blit(title_surf, (640 - title_surf.get_width() // 2, 50))
    
    # 2. 캐릭터 카드들 그리기 (3개 나열 로직)
    card_width = 320 # ⭐️ 카드 폭 변경에 맞춤
    card_spacing = 40 # 간격 약간 조정
    total_width = 3 * card_width + 2 * card_spacing
    start_x = (1280 - total_width) // 2 # 중앙 정렬 시작점
    y = 130 # Y 시작점 약간 위로
    
    rects = []
    keys = ["STUDENT_A", "STUDENT_B", "STUDENT_C"] # ⭐️ 3개의 키 사용 ⭐️

    for i, key in enumerate(keys):
        x = start_x + i * (card_width + card_spacing)
        rect = draw_character_card(x, y, key, selected_key == key)
        rects.append(rect)
    
    # 3. 전투 시작 버튼 (선택 완료)
    start_button = pygame.Rect(900, 600, 250, 80) # 버튼 위치 약간 아래로 조정
    pygame.draw.rect(screen, GREEN, start_button, border_radius=15)
    start_text = font_large.render("선택 완료", True, BLACK)
    screen.blit(start_text, (900 + 125 - start_text.get_width() // 2, 600 + 40 - start_text.get_height() // 2))
    
    # ⭐️ 3개의 소환수 Rect와 시작 버튼 Rect를 반환 ⭐️
    return rects, start_button