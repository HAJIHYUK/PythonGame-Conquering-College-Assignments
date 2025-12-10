# ui/screens/card_detail/view.py
import pygame

def get_font(size):
    return pygame.font.SysFont("malgungothic", size)

def draw_card_detail_screen(screen, card_controller):
    # 반투명 검정 배경
    s = pygame.Surface((1280, 720))
    s.set_alpha(200)
    s.fill((0,0,0))
    screen.blit(s, (0,0))

    font = get_font(40)
    title = font.render("내 덱 목록", True, (255, 255, 255))
    screen.blit(title, (550, 50))

    # 덱 리스트 가져오기
    if card_controller:
        my_cards = card_controller.get_my_deck_info()
    else:
        my_cards = []
    
    # 카드 나열
    y = 150
    small_font = get_font(24)
    
    for i, card in enumerate(my_cards):
        if i >= 15: break # 화면 넘어가면 생략
        
        text = f"{i+1}. {card['name']} (+{card['upgrade_level']}) - {card['description']}"
        surf = small_font.render(text, True, (200, 200, 200))
        screen.blit(surf, (100, y))
        y += 35

    # 닫기 버튼
    close_rect = pygame.Rect(1100, 50, 100, 50)
    pygame.draw.rect(screen, (200, 50, 50), close_rect)
    close_text = small_font.render("닫기", True, (255,255,255))
    screen.blit(close_text, (close_rect.x + 25, close_rect.y + 10))
    
    return {'close': close_rect}