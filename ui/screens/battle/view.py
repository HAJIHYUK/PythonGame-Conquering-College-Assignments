import pygame

# -----------------------------
# 전역 변수
# -----------------------------
screen = None
background = None
font = None
battle_controller = None
monster_image = None   # 몬스터 1개만 사용
popup_active = False
popup_type = None        # "item" 또는 "relic"
popup_key = None         # 어떤 아이템/유물인지

# 색상 상수
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (70, 130, 255)
GRAY = (200, 200, 200)
RED = (255, 100, 100)
GREEN = (100, 255, 100)

card_cache = {}

# -------------------------------------------------
# 카드 이미지 합성 (희귀도 프레임 + 카드 일러스트)
# -------------------------------------------------
def combine_card_image(card_img_path, rarity):
    """
    희귀도 프레임 + 카드 일러스트로 카드 1장을 만드는 함수
    """
    global card_cache
    key = (card_img_path, rarity)

    if key in card_cache:
        return card_cache[key]

    frame_path = f"card/data/cards/card_rare/{rarity}.png"
    frame = pygame.image.load(frame_path).convert_alpha()
    frame = pygame.transform.scale(frame, (150, 220))

    body = pygame.image.load(card_img_path).convert_alpha()
    body = pygame.transform.scale(body, (130, 130))

    final = pygame.Surface((150, 220), pygame.SRCALPHA)
    final.blit(frame, (0, 0))
    final.blit(body, (10, 40))

    card_cache[key] = final
    return final


# -----------------------------
# 몬스터 이미지 로드 (스테이지별)
# -----------------------------
def load_monster_image_by_stage(stage_num):
    monster_table = {
        1: "majorbook1.png",
        2: "textbook_2.png",
        3: "textbook_3.png",
        4: "textbook_4.png",
        5: "mid_boss_001.png",
        6: "textbook_6.png",
        7: "textbook_7.png",
        8: "textbook_8.png",
        9: "coffee_truck_epic.png",
        10: "final_boss_001.png",
    }

    filename = monster_table.get(stage_num, "majorbook1.png")

    try:
        raw = pygame.image.load(f"ui/assets/monster/{filename}").convert_alpha()
        return pygame.transform.scale(raw, (200, 200))
    except Exception as e:
        print(f"[WARNING] 몬스터 이미지 로드 실패: {filename}", e)
        return None


# -----------------------------
# 배틀 화면 초기화
# -----------------------------
def init_battle_screen(display_screen, battle_ctrl, stage_num):
    global screen, battle_controller, background, font, monster_image, card_frame

    screen = display_screen
    battle_controller = battle_ctrl

    font = pygame.font.SysFont("malgungothic", 28)

    bg_raw = pygame.image.load("ui/assets/images/main_stage_bg.png").convert()
    background = pygame.transform.scale(bg_raw, (1280, 720))

    card_frame = pygame.image.load("ui/assets/images/common.png").convert_alpha()
    card_frame = pygame.transform.scale(card_frame, (140, 200))

    monster_image = load_monster_image_by_stage(stage_num)


# -----------------------------
# 플레이어 정보 표시
# -----------------------------
def draw_player_info():
    global screen, font, battle_controller

    p = battle_controller.get_player_info()
    if not p:
        return
    # 배경 박스으로 가독성 향상
    box_x, box_y = 16, 18
    box_w, box_h = 380, 120
    s = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
    s.fill((0, 0, 0, 160))
    screen.blit(s, (box_x, box_y))

    # HP
    hp_label = f"HP: {p['hp']} / {p['max_hp']}"
    hp_shadow = font.render(hp_label, True, BLACK)
    hp_text = font.render(hp_label, True, (255, 220, 220))
    screen.blit(hp_shadow, (box_x + 11, box_y + 8))
    screen.blit(hp_text, (box_x + 10, box_y + 7))

    # MP
    mp_label = f"MP: {p['mp']} / {p['max_mp']}"
    mp_shadow = font.render(mp_label, True, BLACK)
    mp_text = font.render(mp_label, True, (150, 200, 255))
    screen.blit(mp_shadow, (box_x + 11, box_y + 42))
    screen.blit(mp_text, (box_x + 10, box_y + 41))

    # 방어 / 공격
    block_label = f"방어: {p.get('block', 0)}"
    ap_label = f"공격: {p.get('attack_power', 0)}"
    block_shadow = font.render(block_label, True, BLACK)
    block_text = font.render(block_label, True, (200, 220, 200))
    ap_shadow = font.render(ap_label, True, BLACK)
    ap_text = font.render(ap_label, True, (255, 200, 120))

    screen.blit(block_shadow, (box_x + 11, box_y + 74))
    screen.blit(block_text, (box_x + 10, box_y + 73))
    screen.blit(ap_shadow, (box_x + 180 + 11, box_y + 74))
    screen.blit(ap_text, (box_x + 180 + 10, box_y + 73))


# -----------------------------
# 몬스터 표시 (원래 코드 그대로 복구)
# -----------------------------
def draw_monsters(is_targeting_mode=False):
    global screen, battle_controller, monster_image, font

    monster_list = battle_controller.get_monsters_info()
    if not monster_list:
        return []

    rects = []

    screen_width = 1280
    monster_width = 180  # 클릭 판정 영역을 180x180으로 줄임
    spacing = 50
    start_y = 200

    # drawable_indices: 원래 리스트에서 실제 그려야 할 몬스터(살아있거나 pending_death인 것)의 인덱스
    drawable_indices = [i for i, m in enumerate(monster_list) if (not m['is_dead']) or m.get('pending_death', False)]
    drawable_count = len(drawable_indices)
    if drawable_count > 0:
        total_width = drawable_count * monster_width + (drawable_count - 1) * spacing
        start_x = (screen_width - total_width) // 2
        # 위치 맵 생성: monster_index -> (x,y)
        pos_map = {}
        for pos_idx, midx in enumerate(drawable_indices):
            x_pos = start_x + pos_idx * (monster_width + spacing)
            pos_map[midx] = (x_pos, start_y)
    else:
        pos_map = {}

    # 깜빡임 프레임 감소 처리
    if hasattr(battle_controller, "monster_flash_effect"):
        remove_keys = []
        for k in battle_controller.monster_flash_effect:
            battle_controller.monster_flash_effect[k] -= 1
            if battle_controller.monster_flash_effect[k] <= 0:
                remove_keys.append(k)
        for k in remove_keys:
            del battle_controller.monster_flash_effect[k]

    # 몬스터 공격 애니메이션 상태 업데이트 (프레임 단위)
    anim = getattr(battle_controller, 'monster_attack_anim', None)
    if anim and anim.get('active'):
        anim['timer'] += 1
        # 자동 종료
        if anim['timer'] >= anim.get('duration', 6):
            anim['active'] = False
            anim['timer'] = 0
            anim['indices'] = []

    for i, m in enumerate(monster_list):
        # 죽은 몬스터는 그리지 않음(단, pending_death인 경우는 연출을 위해 계속 그립니다)
        if m["is_dead"] and not m.get('pending_death', False):
            rects.append(None)
            continue

        # 위치는 drawable 인덱스 맵에서 가져옵니다 (죽은 몬스터가 빠진 뒤에도 가운데 정렬)
        if i in pos_map:
            x, y = pos_map[i]
        else:
            # 안전한 기본값 (대체 위치)
            x = start_x + i * (monster_width + spacing)
            y = start_y

        # 애니메이션 오프셋 계산 (몬스터가 빠르게 탁 치고 빠지는 모션)
        y_offset = 0
        show_hit_effect = False
        hit_progress = 0.0
        if anim and anim.get('active') and i in anim.get('indices', []):
            t = anim.get('timer', 0)
            dur = anim.get('duration', 6)
            # progress: 0.0 -> 1.0
            progress = min(1.0, max(0.0, t / float(dur)))
            # 빠른 돌진: peak을 앞쪽(0.25)으로 두고 빠르게 복귀
            if progress < 0.25:
                frac = progress / 0.25
                y_offset = int(40 * frac)  # 최대 40px 이동 (빠르고 강한 타격감)
            else:
                frac = (progress - 0.25) / 0.75
                y_offset = int(40 * (1 - frac))

            # 타격 이펙트는 progress가 약 0.15~0.35 사이일 때 표시
            if 0.12 <= progress <= 0.35:
                show_hit_effect = True
                hit_progress = (progress - 0.12) / (0.35 - 0.12)

        # 클릭 판정 rect를 180x180으로 중앙에 맞춤
        rect = pygame.Rect(x + 10, y + 10, 180, 180)
        rects.append(rect)

        if is_targeting_mode:
            pygame.draw.rect(screen, (255, 0, 0), rect.inflate(10, 10), 4, border_radius=10)

        # 깜빡임 효과
        flash = False
        if hasattr(battle_controller, "monster_flash_effect"):
            if i in battle_controller.monster_flash_effect:
                if (battle_controller.monster_flash_effect[i] % 2) == 0:
                    flash = True

        # 깜빡임 끝난 몬스터 죽이기
        if hasattr(battle_controller, "monster_flash_effect"):
            for idx, monster in enumerate(battle_controller.monsters):
                if hasattr(monster, "pending_death") and monster.pending_death:
                    if idx not in battle_controller.monster_flash_effect:
                        monster.hp = 0
                        monster.pending_death = False

        # 몬스터 이미지 그리기 (애니메이션 오프셋 적용)
        if monster_image:
            draw_x = x
            draw_y = y + y_offset
            # 몬스터 이미지는 기존대로 200x200, 클릭 rect는 180x180 중앙
            if flash:
                flash_surf = monster_image.copy()
                flash_surf.fill((255, 255, 255, 0), special_flags=pygame.BLEND_RGB_ADD)
                screen.blit(flash_surf, (draw_x, draw_y))
            else:
                screen.blit(monster_image, (draw_x, draw_y))

            # 타격 이펙트(간단한 슬래시/플래시)
            if show_hit_effect:
                # 밝은 원형 플래시
                alpha = int(200 * (1 - abs(0.5 - hit_progress) * 2))
                s = pygame.Surface((80, 80), pygame.SRCALPHA)
                pygame.draw.circle(s, (255, 220, 80, alpha), (40, 40), 30)
                # 이펙트는 몬스터 중앙보다 약간 아래쪽에 그려서 "탁" 느낌을 줌
                screen.blit(s, (draw_x + 60, draw_y + 80))

                # 추가: 번쩍임(몬스터에 BLEND 추가)
                flash2 = monster_image.copy()
                flash2.fill((255, 180, 120, int(alpha * 0.7)), special_flags=pygame.BLEND_RGB_ADD)
                screen.blit(flash2, (draw_x, draw_y))
        else:
            pygame.draw.rect(screen, (150, 50, 50), rect)

        # HP 표시
        hp_text = font.render(f"HP: {m['hp']}/{m['max_hp']}", True, (255, 80, 80))
        screen.blit(hp_text, (x + 100 - hp_text.get_width() // 2, y - 60))

        # 방어/공격 표시 (attack_power 사용)
        stat_text = font.render(
            f"방어:{m.get('block', 0)} | 공격:{m.get('attack_power', '?')}",
            True,
            (200, 200, 200),
        )
        screen.blit(stat_text, (x + 100 - stat_text.get_width() // 2, y - 30))

    return rects


# -----------------------------
# 카드 틀 + 이미지 합성
# -----------------------------
def generate_full_card_surface(card_info):
    width, height = 140, 200
    surf = pygame.Surface((width, height), pygame.SRCALPHA)

    pygame.draw.rect(surf, (245, 245, 245), (0, 0, width, height), border_radius=10)
    pygame.draw.rect(surf, (50, 50, 50), (0, 0, width, height), 2, border_radius=10)

    # 강화된 카드는 rare 희귀도 사용
    rarity = card_info.get("rarity", "common")
    if card_info.get("upgrade_level", 0) > 0:
        rarity = "rare"
    
    img_path = card_info.get("image_path", "")

    if img_path:
        try:
            ready = combine_card_image(img_path, rarity)
            ready = pygame.transform.scale(ready, (140, 180))
            surf.blit(ready, (0, 10))
        except Exception as e:
            print("[WARN] 카드 이미지 로드 실패:", img_path, e)

    name_font = pygame.font.SysFont("malgungothic", 14, bold=True)
    name_surf = name_font.render(card_info["name"], True, (0, 0, 0))
    surf.blit(name_surf, (10, 5))

    return surf


# -----------------------------
# 손패 카드들 그리기 (카드 설명 5줄, 글자 단위 줄바꿈)
# -----------------------------
def draw_cards(selected_card_index=None):
    global screen, battle_controller, font, card_frame

    cards = battle_controller.get_hand_cards_info()
    rects = []

    card_width = 140
    card_height = 200   # 프레임과 동일하게 200으로 맞춤
    card_gap = 40
    max_width = 1280

    total_cards = len(cards)
    if total_cards == 0:
        return rects

    total_width = total_cards * card_width + (total_cards - 1) * card_gap
    start_x = (max_width - total_width) // 2
    y = 450

    for i, card in enumerate(cards):
        x = start_x + i * (card_width + card_gap)
        card_rect = pygame.Rect(x, y, card_width, card_height)

        # 선택된 카드 강조 표시
        if selected_card_index is not None and i == selected_card_index:
            pygame.draw.rect(screen, (255, 230, 120), (x-6, y-6, card_width+12, card_height+12), border_radius=12)

        screen.blit(card_frame, (x, y))
        
        # 강화된 카드는 노란색 테두리로 표시
        if card.get("upgrade_level", 0) > 0:
            pygame.draw.rect(screen, (255, 215, 0), (x, y, card_width, card_height), 3, border_radius=10)

        name_font = pygame.font.SysFont("malgungothic", 16)
        name_text = name_font.render(card["name"], True, BLACK)
        screen.blit(name_text, (x + 40, y))

        if card["image_path"]:
            try:
                art = pygame.image.load(card["image_path"]).convert_alpha()
                art = pygame.transform.scale(art, (110, 110))
                art_x = x + (card_width // 2 - art.get_width() // 2)
                art_y = y + 20
                screen.blit(art, (art_x, art_y))
            except:
                pass

        cost_font = pygame.font.SysFont("malgungothic", 20, bold=True)
        cost_text = cost_font.render(str(card["cost"]), True, (255, 255, 255))
        pygame.draw.circle(screen, (0, 0, 0), (x + 20, y + 20), 18)
        pygame.draw.circle(screen, (80, 120, 255), (x + 20, y + 20), 16)
        screen.blit(
            cost_text,
            (x + 20 - cost_text.get_width() // 2, y + 20 - cost_text.get_height() // 2),
        )

        # ===== 설명 텍스트 (글자 단위 줄바꿈, 최대 5줄) =====
        desc_font = pygame.font.SysFont("malgungothic", 12)
        desc = card["description"]

        max_width = 120
        lines = []
        line = ""

        for ch in desc:  # 단어가 아니라 "글자" 단위로 확인 (한글 대응)
            test = line + ch
            if desc_font.size(test)[0] > max_width:
                lines.append(line)
                line = ch
            else:
                line = test
        if line:
            lines.append(line)

        for li, d in enumerate(lines[:5]):   # 최대 5줄까지
            desc_text = desc_font.render(d, True, BLACK)
            screen.blit(desc_text, (x + 10, y + 140 + li * 14))
        # ===============================================

        rects.append(card_rect)

    return rects


# -----------------------------
# 아이템 슬롯
# -----------------------------
def draw_item_slots():
    global screen, font, battle_controller

    if battle_controller:
        inventory = battle_controller.get_inventory()
    else:
        inventory = {}

    slot_size = 55
    gap = 15
    start_x = 30
    start_y = 148

    slot_rects = []

    for i, (item_name, count) in enumerate(inventory.items()):
        x = start_x + i * (slot_size + gap)
        y = start_y

        rect = pygame.Rect(x, y, slot_size, slot_size)

        pygame.draw.rect(screen, (70, 75, 70), rect, border_radius=8)
        pygame.draw.rect(screen, (200, 200, 200), rect, 3)

        try:
            icon = pygame.image.load(f"ui/assets/items/{item_name}.png").convert_alpha()
            icon = pygame.transform.scale(icon, (slot_size - 8, slot_size - 8))
            screen.blit(icon, (x + 4, y + 4))
        except Exception:
            pygame.draw.rect(screen, (120, 120, 120), rect.inflate(-8, -8), border_radius=6)

        count_text = font.render(str(count), True, BLACK)
        screen.blit(
            count_text,
            (x + slot_size - 18, y + slot_size - 22),
        )

        slot_rects.append(rect)

    return slot_rects


# -----------------------------
# 유물 슬롯
# -----------------------------
def draw_relic_slots():
    global screen, battle_controller, font

    if not battle_controller:
        return []

    relics = getattr(battle_controller, "relics", [])
    rects = []

    x_start = 30
    y = 210
    size = 50
    gap = 10

    for i, relic_key in enumerate(relics):
        x = x_start + i * (size + gap)
        r = pygame.Rect(x, y, size, size)
        rects.append(r)

        pygame.draw.rect(screen, (80, 80, 80), r, border_radius=8)
        pygame.draw.rect(screen, (200, 200, 200), r, 2)

        try:
            icon = pygame.image.load(f"ui/assets/relics/{relic_key}.png").convert_alpha()
            icon = pygame.transform.scale(icon, (size - 8, size - 8))
            screen.blit(icon, (x + 4, y + 4))
        except Exception:
            pygame.draw.rect(screen, (120, 120, 120), r.inflate(-8, -8), border_radius=6)

    return rects


# -----------------------------
# 전투 로그 (자동 줄바꿈)
# -----------------------------
def draw_logs():
    global screen, font, battle_controller

    logs = battle_controller.get_recent_logs(count=8)

    box_rect = pygame.Rect(960, 50, 320, 300)
    s = pygame.Surface((box_rect.width, box_rect.height))
    s.set_alpha(150)
    s.fill((0, 0, 0))
    screen.blit(s, (box_rect.x, box_rect.y))

    log_font = pygame.font.SysFont("malgungothic", 14)
    max_width = box_rect.width - 20
    y = box_rect.y + 10

    for line in logs:
        words = line.split(" ")
        current = ""
        for w in words:
            test = (current + w + " ").strip()
            if log_font.size(test)[0] > max_width:
                if current:
                    text_surf = log_font.render(current, True, (255, 255, 255))
                    screen.blit(text_surf, (box_rect.x + 10, y))
                    y += 22
                    if y > box_rect.y + box_rect.height - 20:
                        return
                current = w + " "
            else:
                current = test + " "
        current = current.strip()
        if current:
            text_surf = log_font.render(current, True, (255, 255, 255))
            screen.blit(text_surf, (box_rect.x + 10, y))
            y += 22
            if y > box_rect.y + box_rect.height - 20:
                return


# -----------------------------
# 턴 종료 버튼
# -----------------------------
def draw_end_turn_button():
    global screen, font

    rect = pygame.Rect(1080, 550, 180, 60)

    shadow_rect = rect.copy()
    shadow_rect.y += 4
    pygame.draw.rect(screen, (50, 80, 180), shadow_rect, border_radius=15)

    pygame.draw.rect(screen, (80, 130, 255), rect, border_radius=15)
    pygame.draw.rect(screen, (255, 255, 255), rect, 3, border_radius=15)

    text = font.render("턴 종료", True, (255, 255, 255))
    screen.blit(
        text,
        (rect.x + 90 - text.get_width() // 2, rect.y + 30 - text.get_height() // 2),
    )

    return rect


# -----------------------------
# HP -5 드로우 버튼
# -----------------------------
def draw_hp_draw_button():
    global screen, font

    rect = pygame.Rect(1080, 630, 180, 50)

    shadow_rect = rect.copy()
    shadow_rect.y += 3
    pygame.draw.rect(screen, (150, 50, 50), shadow_rect, border_radius=15)

    pygame.draw.rect(screen, (220, 70, 70), rect, border_radius=15)
    pygame.draw.rect(screen, (255, 255, 255), rect, 3, border_radius=15)

    text = font.render("HP -5 드로우", True, (255, 255, 255))
    screen.blit(
        text,
        (rect.x + 90 - text.get_width() // 2, rect.y + 25 - text.get_height() // 2),
    )

    return rect


# -----------------------------
# 아이템/유물 상세 팝업 (사용 확인 버튼 포함)
# -----------------------------
def draw_detail_popup():
    global screen, font, popup_active, popup_type, popup_key, battle_controller

    # 1. 아이템 사용 확인 팝업 (우선순위 높음)
    if battle_controller and getattr(battle_controller, 'item_confirmation_pending', False):
        info = battle_controller.selected_item_info
        if not info:
            return {}

        popup_rect = pygame.Rect(300, 150, 680, 420)
        # 배경 (반투명 검정 + 테두리)
        s = pygame.Surface((680, 420), pygame.SRCALPHA)
        s.fill((0, 0, 0, 230))
        screen.blit(s, (300, 150))
        pygame.draw.rect(screen, (255, 255, 255), popup_rect, 4, border_radius=20)

        title_font = pygame.font.SysFont("malgungothic", 32, bold=True)
        body_font = pygame.font.SysFont("malgungothic", 22)
        btn_font = pygame.font.SysFont("malgungothic", 24, bold=True)

        # 제목 & 설명
        title = title_font.render(info["name"], True, (255, 255, 100))
        screen.blit(title, (popup_rect.x + 40, popup_rect.y + 40))

        desc_lines = wrap_text(info["description"], body_font, 400)
        for i, line in enumerate(desc_lines):
            t = body_font.render(line, True, (220, 220, 220))
            screen.blit(t, (popup_rect.x + 40, popup_rect.y + 120 + i * 30))

        # 아이콘 (있다면)
        try:
            icon = pygame.image.load(f"ui/assets/items/{info['key']}.png").convert_alpha()
            icon = pygame.transform.scale(icon, (150, 150))
            screen.blit(icon, (popup_rect.x + 480, popup_rect.y + 40))
        except:
            pass

        # 버튼 그리기 (사용 / 취소)
        confirm_rect = pygame.Rect(popup_rect.x + 100, popup_rect.y + 320, 200, 60)
        cancel_rect = pygame.Rect(popup_rect.x + 380, popup_rect.y + 320, 200, 60)

        # 사용 버튼 (초록)
        pygame.draw.rect(screen, (50, 180, 50), confirm_rect, border_radius=10)
        pygame.draw.rect(screen, (255, 255, 255), confirm_rect, 2, border_radius=10)
        c_text = btn_font.render("사용하기", True, (255, 255, 255))
        screen.blit(c_text, (confirm_rect.centerx - c_text.get_width()//2, confirm_rect.centery - c_text.get_height()//2))

        # 취소 버튼 (빨강)
        pygame.draw.rect(screen, (180, 50, 50), cancel_rect, border_radius=10)
        pygame.draw.rect(screen, (255, 255, 255), cancel_rect, 2, border_radius=10)
        x_text = btn_font.render("취소", True, (255, 255, 255))
        screen.blit(x_text, (cancel_rect.centerx - x_text.get_width()//2, cancel_rect.centery - x_text.get_height()//2))

        return {'confirm_btn': confirm_rect, 'cancel_btn': cancel_rect}

    # 2. 단순 정보 팝업 (기존 로직)
    if not popup_active or not popup_type:
        return {}

    popup_rect = pygame.Rect(300, 150, 680, 420)
    pygame.draw.rect(screen, (0, 0, 0), popup_rect, border_radius=20)
    pygame.draw.rect(screen, (255, 255, 255), popup_rect, 4, border_radius=20)

    title_font = pygame.font.SysFont("malgungothic", 32, bold=True)
    body_font = pygame.font.SysFont("malgungothic", 22)

    if popup_type == "item":
        from stage.model.shop_model import SHOP_ITEMS

        item = SHOP_ITEMS.get(popup_key)
        if not item:
            return {}

        title = title_font.render(item["name"], True, (255, 255, 255))
        screen.blit(title, (popup_rect.x + 40, popup_rect.y + 40))

        desc = body_font.render(item["description"], True, (255, 255, 255))
        screen.blit(desc, (popup_rect.x + 40, popup_rect.y + 120))

        try:
            icon = pygame.image.load(f"ui/assets/items/{popup_key}.png").convert_alpha()
            icon = pygame.transform.scale(icon, (120, 120))
            screen.blit(icon, (popup_rect.x + 420, popup_rect.y + 40))
        except:
            pass

    elif popup_type == "relic":
        from stage.model.relic_model import RELIC_DEFINITIONS

        relic = RELIC_DEFINITIONS.get(popup_key)
        if not relic:
            return {}

        title = title_font.render(relic["name"], True, (255, 255, 255))
        screen.blit(title, (popup_rect.x + 40, popup_rect.y + 40))

        desc = body_font.render(relic["description"], True, (255, 255, 255))
        screen.blit(desc, (popup_rect.x + 40, popup_rect.y + 120))

        try:
            icon = pygame.image.load(f"ui/assets/relics/{popup_key}.png").convert_alpha()
            icon = pygame.transform.scale(icon, (120, 120))
            screen.blit(icon, (popup_rect.x + 420, popup_rect.y + 40))
        except:
            pass
    
    return {} # 버튼 없음


def wrap_text(text, font_obj, max_width):
    words = text.split()
    lines = []
    current = ""

    for w in words:
        test = (current + w + " ").strip()
        if font_obj.size(test)[0] > max_width:
            lines.append(current)
            current = w + " "
        else:
            current = test + " "

    if current.strip():
        lines.append(current.strip())

    return lines


def set_popup(active, p_type=None, key=None):
    global popup_active, popup_type, popup_key
    popup_active = active
    popup_type = p_type
    popup_key = key


# -----------------------------
# 전체 배틀 화면 그리기 (메인에서 호출)
# -----------------------------
def draw_battle_screen(selected_card_index=None):
    """
    selected_card_index:
      - None: 평상시(타겟 선택 X)
      - int: 특정 카드가 타겟 선택 중일 때, 그 카드의 인덱스
    """
    global screen, background, battle_controller

    if not screen or not battle_controller:
        return [], None, None, [], [], []

    # 화면 흔들림 처리를 위해 임시 Surface에 전체를 그림
    temp = pygame.Surface((1280, 720))
    orig_screen = screen
    # 라우팅: 다른 draw_* 함수들이 전역 screen을 사용하므로 임시로 바꿔서 그린다
    globals()['screen'] = temp

    temp.blit(background, (0, 0))

    draw_player_info()
    monster_rects = draw_monsters(is_targeting_mode=(selected_card_index is not None))

    card_rects = draw_cards(selected_card_index)
    item_rects = draw_item_slots()
    relic_rects = draw_relic_slots()
    draw_logs()

    end_turn_rect = draw_end_turn_button()
    draw_button = draw_hp_draw_button()
    
    # 팝업 그리기 (항상 최상단에 표시)
    popup_buttons = draw_detail_popup()

    if selected_card_index is not None:
        guide_text = font.render("공격 대상을 선택하세요!", True, (255, 255, 0))
        text_rect = guide_text.get_rect(center=(640, 100))
        bg_rect = text_rect.inflate(20, 10)
        pygame.draw.rect(screen, (0, 0, 0), bg_rect, border_radius=10)
        pygame.draw.rect(screen, (255, 255, 0), bg_rect, 2, border_radius=10)
        screen.blit(guide_text, text_rect)

        # 선택한 카드 정보 표시 (우측 로그 아래로 이동, 반투명 처리)
        try:
            hand = battle_controller.get_hand_cards_info()
            if 0 <= selected_card_index < len(hand):
                ci = hand[selected_card_index]
                
                # 위치 및 크기 조정 (로그 창 아래)
                info_w = 300
                info_h = 100
                info_x = 960
                info_y = 360
                
                # 반투명 배경 Surface 생성
                info_surf = pygame.Surface((info_w, info_h), pygame.SRCALPHA)
                info_surf.fill((0, 0, 0, 180)) # 검정색, 투명도 180
                
                # 테두리 (Surface 위에 그리기)
                pygame.draw.rect(info_surf, (200, 200, 80), (0, 0, info_w, info_h), 2, border_radius=8)
                
                # 화면에 블릿
                screen.blit(info_surf, (info_x, info_y))

                name_font = pygame.font.SysFont("malgungothic", 18, bold=True)
                desc_font = pygame.font.SysFont("malgungothic", 14)
                
                # 이름 & 코스트
                name_s = name_font.render(f"{ci.get('name', '')} (Cost: {ci.get('cost', '')})", True, (255,255,220))
                screen.blit(name_s, (info_x + 10, info_y + 8))

                # 파워
                power = ci.get('power')
                power_s = desc_font.render(f"Power: {power}", True, (220, 220, 220))
                screen.blit(power_s, (info_x + 10, info_y + 35))

                # 설명 (자동 줄바꿈)
                desc = ci.get('description', '')
                max_desc_width = info_w - 20
                
                # 글자 단위 줄바꿈 로직
                lines = []
                line = ""
                for ch in desc:
                    test = line + ch
                    if desc_font.size(test)[0] > max_desc_width:
                        lines.append(line)
                        line = ch
                    else:
                        line = test
                if line:
                    lines.append(line)
                
                # 최대 2줄만 표시
                for i, d_line in enumerate(lines[:2]):
                    ds = desc_font.render(d_line, True, (200,200,200))
                    screen.blit(ds, (info_x + 10, info_y + 55 + (i * 18)))

        except Exception:
            pass

    # --- 임시 Surface에서 메인 화면으로 흔들림 오프셋을 적용해 블릿 ---
    # 흔들기 정보는 battle_controller.screen_shake에서 가져온다
    shake_x, shake_y = 0, 0
    try:
        ss = getattr(battle_controller, 'screen_shake', None)
        if ss and ss.get('active'):
            t = ss.get('timer', 0)
            dur = max(1, ss.get('duration', 1))
            mag = ss.get('magnitude', 6)
            # simple easing: intensity decreases over time
            frac = 1.0 - (t / float(dur))
            # oscillate using sine-like pattern via t
            import math
            shake_x = int(math.sin(t * 2.5) * mag * frac)
            shake_y = int(math.cos(t * 3.1) * (mag//2) * frac)
            ss['timer'] = t + 1
            if ss['timer'] >= dur:
                ss['active'] = False
                ss['timer'] = 0
    except Exception:
        shake_x, shake_y = 0, 0

    # 원래 screen 변수로 복원
    globals()['screen'] = orig_screen
    orig_screen.blit(temp, (shake_x, shake_y))

    return card_rects, end_turn_rect, draw_button, item_rects, monster_rects, relic_rects, popup_buttons
