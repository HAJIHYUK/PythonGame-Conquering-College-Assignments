# ui/screens/shop/view.py
import pygame
import os

def get_font(size):
    return pygame.font.SysFont("malgungothic", size)

def load_image(path):
    full_path = os.path.join("ui", "assets", "images", os.path.basename(path))
    if os.path.exists(full_path):
        return pygame.image.load(full_path)
    return None

def draw_shop_screen(screen, stage_controller, shop_mode='NORMAL', shop_message="", preview_instance=None):
    """
    상점 화면 그리기 (모드 지원)
    shop_mode: 'NORMAL', 'SELECT_REMOVE', 'SELECT_UPGRADE'
    """
    # 배경
    bg = load_image("shop_bg.png")
    if bg:
        bg = pygame.transform.scale(bg, (1280, 720))
        screen.blit(bg, (0, 0))
    else:
        screen.fill((50, 30, 10))

    # 플레이어 정보 (가독성 향상: 반투명 박스 + 그림자)
    p_stat = stage_controller.get_player_status()
    font = get_font(30)

    box_x, box_y = 40, 36
    box_w, box_h = 560, 64
    s = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
    s.fill((0, 0, 0, 150))
    screen.blit(s, (box_x, box_y))

    gold_label = f"골드: {p_stat['gold']} G"
    gold_shadow = font.render(gold_label, True, (0, 0, 0))
    gold_text = font.render(gold_label, True, (255, 215, 0))
    screen.blit(gold_shadow, (box_x + 11, box_y + 6))
    screen.blit(gold_text, (box_x + 10, box_y + 5))

    hp = p_stat.get('hp', 100)
    max_hp = p_stat.get('max_hp', 100)
    hp_label = f"HP: {hp} / {max_hp}"
    hp_shadow = font.render(hp_label, True, (0, 0, 0))
    hp_text = font.render(hp_label, True, (255, 100, 100))
    screen.blit(hp_shadow, (box_x + 320 + 11, box_y + 6))
    screen.blit(hp_text, (box_x + 320 + 10, box_y + 5))

    # 버튼 및 카드 영역 정의
    ui_elements = {'buttons': {}, 'cards': []}
    btn_font = get_font(24)

    # --- 모드별 안내 문구 (상단) ---
    msg = ""
    if shop_mode == 'NORMAL':
        msg = "편의점에 오신 것을 환영합니다."
    elif shop_mode == 'SELECT_REMOVE':
        msg = "제거할 카드를 선택하세요. (비용: 50G)"
    elif shop_mode == 'SELECT_UPGRADE':
        msg = "강화할 카드를 선택하세요. (비용: 50G)"
    elif shop_mode == 'SELECT_SWAP':
        msg = "교체할 카드를 선택하세요."
    
    msg_surf = get_font(36).render(msg, True, (255, 255, 255))
    screen.blit(msg_surf, (400, 130))

    # --- 기본 버튼 (NORMAL 모드일 때만 활성화, 나머지는 취소 버튼) ---
    if shop_mode == 'NORMAL':
        # 1. 포션 구매
        potion_rect = pygame.Rect(100, 200, 300, 100)
        pygame.draw.rect(screen, (200, 50, 50), potion_rect)
        pygame.draw.rect(screen, (255, 255, 255), potion_rect, 3)
        text = btn_font.render(f"포션 구매 ({stage_controller.PRICE_POTION}G)", True, (255, 255, 255))
        screen.blit(text, (potion_rect.x + 20, potion_rect.y + 35))
        ui_elements['buttons']['potion'] = potion_rect

        # 2. 카드 제거 (모드 변경)
        remove_rect = pygame.Rect(500, 200, 300, 100)
        pygame.draw.rect(screen, (100, 100, 100), remove_rect)
        pygame.draw.rect(screen, (255, 255, 255), remove_rect, 3)
        text = btn_font.render(f"카드 제거 ({stage_controller.PRICE_REMOVE}G)", True, (255, 255, 255))
        screen.blit(text, (remove_rect.x + 20, remove_rect.y + 35))
        ui_elements['buttons']['mode_remove'] = remove_rect

        # 3. 카드 강화 (모드 변경)
        upgrade_rect = pygame.Rect(900, 200, 300, 100)
        pygame.draw.rect(screen, (50, 50, 200), upgrade_rect)
        pygame.draw.rect(screen, (255, 255, 255), upgrade_rect, 3)
        text = btn_font.render(f"카드 강화 ({stage_controller.PRICE_UPGRADE}G)", True, (255, 255, 255))
        screen.blit(text, (upgrade_rect.x + 20, upgrade_rect.y + 35))
        ui_elements['buttons']['mode_upgrade'] = upgrade_rect

        # 4. 나가기
        exit_rect = pygame.Rect(1000, 600, 200, 80)
        pygame.draw.rect(screen, (50, 200, 50), exit_rect)
        text = btn_font.render("나가기", True, (0, 0, 0))
        screen.blit(text, (exit_rect.x + 60, exit_rect.y + 25))
        ui_elements['buttons']['exit'] = exit_rect

    else:
        # 선택 모드일 때: 취소 버튼
        cancel_rect = pygame.Rect(1000, 600, 200, 80)
        pygame.draw.rect(screen, (150, 50, 50), cancel_rect)
        text = btn_font.render("취소", True, (255, 255, 255))
        screen.blit(text, (cancel_rect.x + 70, cancel_rect.y + 25))
        ui_elements['buttons']['cancel'] = cancel_rect

    # --- 덱 리스트 표시 ---
    deck = stage_controller.get_deck_list()
    y_off = 350
    x_off = 50
    card_w, card_h = 220, 60
    small_font = get_font(18)
    
    for i, card in enumerate(deck[:15]):
        col = i % 5
        row = i // 5
        x = x_off + col * (card_w + 20)
        y = y_off + row * (card_h + 20)
        
        card_rect = pygame.Rect(x, y, card_w, card_h)
        
        bg_color = (50, 50, 50)
        if shop_mode != 'NORMAL':
            bg_color = (80, 80, 100)
            
        pygame.draw.rect(screen, bg_color, card_rect, border_radius=5)
        
        # 강화된 카드는 노란색 테두리로 표시
        border_color = (200, 200, 200)
        if card['upgrade_level'] > 0:
            border_color = (255, 215, 0)  # Gold color
        pygame.draw.rect(screen, border_color, card_rect, 2, border_radius=5)
        
        mod_str = f"(+{card['upgrade_level']})" if card['upgrade_level'] > 0 else ""
        card_text = f"{card['name']} {mod_str}"
        surf = small_font.render(card_text, True, (255, 255, 255))
        screen.blit(surf, (x + 10, y + 10))
        
        info_text = f"Atk: {card['power']} / Cost: {card['cost']}"
        info_surf = get_font(14).render(info_text, True, (200, 200, 200))
        screen.blit(info_surf, (x + 10, y + 35))
        
        # 카드 클릭 영역은 NORMAL 모드에서도 활성화하여 상세보기 지원
        ui_elements['cards'].append({'rect': card_rect, 'instance_id': card['instance_id']})

    # --- 결과 메시지 (하단 중앙) ---
    if shop_message:
        msg_font = get_font(28)
        text_surf = msg_font.render(shop_message, True, (100, 255, 255))
        text_rect = text_surf.get_rect(center=(640, 680))
        
        bg_rect = text_rect.inflate(20, 10)
        pygame.draw.rect(screen, (0, 0, 0), bg_rect, border_radius=10)
        pygame.draw.rect(screen, (100, 255, 255), bg_rect, 2, border_radius=10)
        
        screen.blit(text_surf, text_rect)

    return ui_elements