# ui/screens/relic/view.py
import pygame
import os

def get_font(size):
    return pygame.font.SysFont("malgungothic", size)

def draw_relic_screen(screen, stage_controller):
    # 배경 이미지 적용
    try:
        bg_image = pygame.image.load(os.path.join("ui", "assets", "images", "relic_bg.png"))
        bg_image = pygame.transform.scale(bg_image, (1280, 720))
        screen.blit(bg_image, (0, 0))
    except Exception:
        # 이미지 없으면 기존 반투명 검정 배경 사용
        s = pygame.Surface((1280, 720))
        s.set_alpha(220)
        s.fill((0, 0, 0))
        screen.blit(s, (0, 0))

    font = get_font(40)
    small_font = get_font(24)
    desc_font = get_font(18)

    # --- 유물 목록 ---
    title = font.render("보유 유물", True, (255, 255, 100))
    # 타이틀 뒤에 반투명 박스
    t_rect = title.get_rect(topleft=(100, 50))
    t_bg = pygame.Surface((t_rect.width+20, t_rect.height+8), pygame.SRCALPHA)
    t_bg.fill((0,0,0,160))
    screen.blit(t_bg, (t_rect.x-10, t_rect.y-4))
    screen.blit(title, (100, 50))

    relics = stage_controller.player.relics
    y = 120

    # 유물 효과 설명 (하드코딩)
    relic_names = {
        "student_id": "학생증",
        "diploma": "졸업장",
        "first_prize_coupon": "1등 경품 쿠폰",
        "exam_archive": "족보",
        "free_meal_pass": "학식 무료 이용권",
    }
    relic_desc = {
        "student_id": "방어력 +10",
        "diploma": "공격력 +10",
        "first_prize_coupon": "모든 카드 비용 1 감소",
        "exam_archive": "기본 마나 +2",
        # ★ 여기만 변경됨: 아이템 지급 → 최대 HP +20 (영구)
        "free_meal_pass": "최대 HP +20 (영구)",
    }

    if not relics:
        text = small_font.render("보유한 유물이 없습니다.", True, (200, 200, 200))
        rect = text.get_rect(topleft=(100, y))
        bg = pygame.Surface((rect.width+12, rect.height+6), pygame.SRCALPHA)
        bg.fill((0,0,0,140))
        screen.blit(bg, (rect.x-6, rect.y-3))
        screen.blit(text, (100, y))
    else:
        for r in relics:
            kor_name = relic_names.get(r, r)
            name_text = small_font.render(f"- {kor_name}", True, (255, 255, 255))
            desc_text = desc_font.render(relic_desc.get(r, "알 수 없는 효과"), True, (200, 200, 200))

            n_rect = name_text.get_rect(topleft=(100, y))
            d_rect = desc_text.get_rect(topleft=(300, y+5))
            n_bg = pygame.Surface((n_rect.width+10, n_rect.height+4), pygame.SRCALPHA)
            n_bg.fill((0,0,0,120))
            d_bg = pygame.Surface((d_rect.width+10, d_rect.height+4), pygame.SRCALPHA)
            d_bg.fill((0,0,0,100))
            screen.blit(n_bg, (n_rect.x-5, n_rect.y-2))
            screen.blit(d_bg, (d_rect.x-5, d_rect.y-2))
            screen.blit(name_text, (100, y))
            screen.blit(desc_text, (300, y + 5))
            y += 40

    # --- 아이템(인벤토리) 목록 ---
    title2 = font.render("소지품 (인벤토리)", True, (100, 255, 100))
    t2_rect = title2.get_rect(topleft=(700, 50))
    t2_bg = pygame.Surface((t2_rect.width+20, t2_rect.height+8), pygame.SRCALPHA)
    t2_bg.fill((0,0,0,160))
    screen.blit(t2_bg, (t2_rect.x-10, t2_rect.y-4))
    screen.blit(title2, (700, 50))

    inventory = stage_controller.player.inventory
    y = 120

    item_names = {
        "hp_potion": "체력 포션",
        "strength_potion": "힘 포션",
        "shield_potion": "방어 포션",
        "attack_buff": "공격력 강화권",
    }
    item_desc = {
        "hp_potion": "체력 20 회복",
        "strength_potion": "이번 전투 공격력 +2",
        "shield_potion": "전투 중 방어도 +10",
        "attack_buff": "공격력 +10",
    }

    if not inventory:
        text = small_font.render("소지품이 없습니다.", True, (200, 200, 200))
        rect = text.get_rect(topleft=(700, y))
        bg = pygame.Surface((rect.width+12, rect.height+6), pygame.SRCALPHA)
        bg.fill((0,0,0,140))
        screen.blit(bg, (rect.x-6, rect.y-3))
        screen.blit(text, (700, y))
    else:
        for item, count in inventory.items():
            if count > 0:
                kor_name = item_names.get(item, item)
                name_text = small_font.render(f"- {kor_name} x{count}", True, (255, 255, 255))
                desc_text = desc_font.render(item_desc.get(item, "알 수 없는 아이템"), True, (200, 200, 200))

                n_rect = name_text.get_rect(topleft=(700, y))
                d_rect = desc_text.get_rect(topleft=(950, y+5))
                n_bg = pygame.Surface((n_rect.width+10, n_rect.height+4), pygame.SRCALPHA)
                n_bg.fill((0,0,0,120))
                d_bg = pygame.Surface((d_rect.width+10, d_rect.height+4), pygame.SRCALPHA)
                d_bg.fill((0,0,0,100))
                screen.blit(n_bg, (n_rect.x-5, n_rect.y-2))
                screen.blit(d_bg, (d_rect.x-5, d_rect.y-2))
                screen.blit(name_text, (700, y))
                screen.blit(desc_text, (950, y + 5))
                y += 40

    # 닫기 버튼
    close_rect = pygame.Rect(540, 600, 200, 80)
    pygame.draw.rect(screen, (200, 50, 50), close_rect)
    # 닫기 버튼 텍스트 뒤에 반투명 박스
    close_text = get_font(30).render("닫기", True, (255, 255, 255))
    c_rect = close_text.get_rect(center=(close_rect.x + 100, close_rect.y + 40))
    c_bg = pygame.Surface((c_rect.width+16, c_rect.height+8), pygame.SRCALPHA)
    c_bg.fill((0,0,0,120))
    screen.blit(c_bg, (c_rect.x-8, c_rect.y-4))
    screen.blit(close_text, (close_rect.x + 70, close_rect.y + 20))

    return close_rect
