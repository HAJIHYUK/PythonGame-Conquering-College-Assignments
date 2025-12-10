# ui/screens/event/view.py
import pygame
import os

def get_font(size):
    return pygame.font.SysFont("malgungothic", size)

def load_background(image_name):
    """배경 이미지 로드"""
    try:
        path = f"ui/assets/images/{image_name}"
        if os.path.exists(path):
            img = pygame.image.load(path).convert()
            return pygame.transform.scale(img, (1280, 720))
    except Exception as e:
        print(f"[WARNING] Failed to load background: {image_name}, {e}")
    return None

def draw_event_screen(screen, stage_controller, result_message=None):
    # 기본 배경 설정
    bg_image = None
    
    # 결과 메시지가 없으면 이벤트 타입별 배경 로드
    if not result_message:
        event_info = stage_controller.get_current_event()
        if event_info['has_event']:
            etype = event_info['event_type']
            if etype in ['rest']:
                bg_image = load_background("good_bg.png")
            elif etype in ['devil', 'trap']:
                bg_image = load_background("bad_bg.png")
            elif etype == 'roulette':
                bg_image = load_background("roll_bg.png")
    
    # 배경 그리기
    if bg_image:
        screen.blit(bg_image, (0, 0))
    else:
        screen.fill((20, 20, 40))

    # --- 1. 결과 메시지가 있을 때 (이벤트 처리 후) ---
    if result_message:
        # 반투명 배경 박스
        overlay = pygame.Surface((1280, 720), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))
        
        # 결과 텍스트 (색상 태그 파싱)
        font = get_font(36)
        lines = result_message.split("\n")
        y = 200
        for line in lines:
            # [RED], [GREEN] 태그 파싱하여 색상 지정
            parts = []
            current_color = (100, 255, 100)  # 기본 초록색
            current_text = ""
            
            i = 0
            while i < len(line):
                if line[i:i+5] == "[RED]":
                    # 이전 텍스트 저장
                    if current_text:
                        parts.append((current_text, current_color))
                        current_text = ""
                    current_color = (255, 100, 100)  # 빨간색
                    i += 5
                elif line[i:i+8] == "[GREEN]":
                    # 이전 텍스트 저장
                    if current_text:
                        parts.append((current_text, current_color))
                        current_text = ""
                    current_color = (100, 255, 100)  # 초록색
                    i += 8
                elif line[i:i+6] == "[/RED]" or line[i:i+9] == "[/GREEN]":
                    # 태그 끝
                    if current_text:
                        parts.append((current_text, current_color))
                        current_text = ""
                    current_color = (100, 255, 100)  # 기본 초록색
                    i += 6 if line[i:i+6] == "[/RED]" else 9
                else:
                    current_text += line[i]
                    i += 1
            
            # 마지막 텍스트 저장
            if current_text:
                parts.append((current_text, current_color))
            
            # 텍스트 렌더링
            if not parts:
                parts = [(line, (100, 255, 100))]
            
            x_offset = 640
            total_width = sum(font.size(text)[0] for text, _ in parts)
            x_offset -= total_width // 2
            
            for text, color in parts:
                text_surf = font.render(text, True, color)
                screen.blit(text_surf, (x_offset, y))
                x_offset += text_surf.get_width()
            
            y += 50
            
        # 확인(나가기) 버튼
        confirm_rect = pygame.Rect(500, 500, 280, 80)
        pygame.draw.rect(screen, (50, 150, 50), confirm_rect)
        pygame.draw.rect(screen, (255, 255, 255), confirm_rect, 3)
        
        btn_text = get_font(30).render("확인", True, (255, 255, 255))
        screen.blit(btn_text, (confirm_rect.x + 110, confirm_rect.y + 20))
        
        return {'confirm': confirm_rect}

    # --- 2. 이벤트 선택 화면 (이벤트 처리 전) ---
    event_info = stage_controller.get_current_event()
    if not event_info['has_event']:
        # 이벤트가 없거나 끝났으면 나가기 버튼만 표시
        # 반투명 오버레이
        overlay = pygame.Surface((1280, 720), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        screen.blit(overlay, (0, 0))
        
        font = get_font(40)
        text = font.render("이동 중...", True, (255, 255, 255))
        screen.blit(text, (500, 300))
        
        btn_rect = pygame.Rect(500, 500, 280, 80)
        pygame.draw.rect(screen, (100, 100, 100), btn_rect)
        btn_text = get_font(30).render("계속하기", True, (255, 255, 255))
        screen.blit(btn_text, (btn_rect.x + 80, btn_rect.y + 20))
        return {'continue': btn_rect}

    etype = event_info['event_type']
    msg = event_info['message']

    # 반투명 오버레이로 텍스트 가독성 개선
    overlay = pygame.Surface((1280, 720), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 120))
    screen.blit(overlay, (0, 0))

    # 메시지 표시 (제목 배경박스)
    font = get_font(36)
    msg_lines = msg.split("\n")
    max_width = 0
    for line in msg_lines:
        w = font.size(line)[0]
        if w > max_width:
            max_width = w
    
    # 여백을 좀 더 넉넉하게 조정 (좌우 40->100, 상하 20->60)
    msg_box_w = max_width + 100
    msg_box_h = len(msg_lines) * 50 + 60
    
    # 박스 위치 및 그리기
    msg_box_rect = pygame.Rect((1280 - msg_box_w) // 2, 80, msg_box_w, msg_box_h)
    pygame.draw.rect(screen, (10, 10, 10), msg_box_rect, border_radius=15)
    pygame.draw.rect(screen, (200, 200, 200), msg_box_rect, 3, border_radius=15)
    
    # 텍스트 그리기 (박스 내부 상대 좌표로 배치)
    # 첫 번째 줄의 중심 Y 좌표 계산: 박스 시작 Y + 상단 여백 + 줄 높이/2
    start_y_center = msg_box_rect.y + 30 + 25 
    
    for i, line in enumerate(msg_lines):
        msg_surf = font.render(line, True, (255, 255, 100))
        # 각 줄의 Y 중심 좌표
        line_cy = start_y_center + (i * 50)
        msg_rect = msg_surf.get_rect(center=(640, line_cy))
        screen.blit(msg_surf, msg_rect)

    buttons = {}
    btn_font = get_font(24)

    # 이벤트 타입별 버튼 구성
    if etype == 'devil':
        # 옵션 1: 카드 교체 (체력 -50)
        r1 = pygame.Rect(100, 380, 520, 120)
        pygame.draw.rect(screen, (200, 50, 50), r1, border_radius=10)
        pygame.draw.rect(screen, (255, 255, 255), r1, 2, border_radius=10)
        t1 = btn_font.render("체력 50 바치고 카드 교체", True, (255, 255, 255))
        t1_rect = t1.get_rect(center=(r1.centerx, r1.centery))
        screen.blit(t1, t1_rect)
        buttons['devil_card'] = r1

        # 옵션 2: 공격력 증가 (체력 -50)
        r2 = pygame.Rect(660, 380, 520, 120)
        pygame.draw.rect(screen, (200, 50, 50), r2, border_radius=10)
        pygame.draw.rect(screen, (255, 255, 255), r2, 2, border_radius=10)
        t2 = btn_font.render("체력 50 바치고 공격력 +10", True, (255, 255, 255))
        t2_rect = t2.get_rect(center=(r2.centerx, r2.centery))
        screen.blit(t2, t2_rect)
        buttons['devil_attack'] = r2

    elif etype == 'rest':
        # 옵션 1: 체력 회복
        r1 = pygame.Rect(100, 320, 350, 100)
        pygame.draw.rect(screen, (50, 200, 50), r1, border_radius=10)
        pygame.draw.rect(screen, (255, 255, 255), r1, 2, border_radius=10)
        t1 = btn_font.render("체력 50 회복", True, (0, 0, 0))
        t1_rect = t1.get_rect(center=(r1.centerx, r1.centery))
        screen.blit(t1, t1_rect)
        buttons['rest_heal'] = r1
        
        # 옵션 2: 카드 교체
        r2 = pygame.Rect(465, 320, 350, 100)
        pygame.draw.rect(screen, (50, 100, 200), r2, border_radius=10)
        pygame.draw.rect(screen, (255, 255, 255), r2, 2, border_radius=10)
        t2 = btn_font.render("카드 교체", True, (255, 255, 255))
        t2_rect = t2.get_rect(center=(r2.centerx, r2.centery))
        screen.blit(t2, t2_rect)
        buttons['rest_card'] = r2

        # 옵션 3: 공격력 증가
        r3 = pygame.Rect(830, 320, 350, 100)
        pygame.draw.rect(screen, (200, 100, 50), r3, border_radius=10)
        pygame.draw.rect(screen, (255, 255, 255), r3, 2, border_radius=10)
        t3 = btn_font.render("공격력 +10", True, (255, 255, 255))
        t3_rect = t3.get_rect(center=(r3.centerx, r3.centery))
        screen.blit(t3, t3_rect)
        buttons['rest_attack'] = r3

    elif etype == 'roulette':
        # 룰렛 돌리기 버튼
        r1 = pygame.Rect(340, 380, 600, 120)
        pygame.draw.rect(screen, (200, 200, 50), r1, border_radius=10)
        pygame.draw.rect(screen, (255, 255, 255), r1, 2, border_radius=10)
        t1 = btn_font.render("룰렛 돌리기!", True, (0, 0, 0))
        t1_rect = t1.get_rect(center=(r1.centerx, r1.centery))
        screen.blit(t1, t1_rect)
        buttons['roulette_spin'] = r1
    
    elif etype == 'trap':
        # 함정 - 체력 감소
        r1 = pygame.Rect(100, 380, 520, 120)
        pygame.draw.rect(screen, (150, 50, 50), r1, border_radius=10)
        pygame.draw.rect(screen, (255, 255, 255), r1, 2, border_radius=10)
        t1 = btn_font.render("체력 50 감소 감수", True, (255, 255, 255))
        t1_rect = t1.get_rect(center=(r1.centerx, r1.centery))
        screen.blit(t1, t1_rect)
        buttons['trap_hp'] = r1

        # 함정 - 카드 제거
        r2 = pygame.Rect(660, 380, 520, 120)
        pygame.draw.rect(screen, (100, 100, 100), r2, border_radius=10)
        pygame.draw.rect(screen, (255, 255, 255), r2, 2, border_radius=10)
        t2 = btn_font.render("랜덤 카드 2장 제거", True, (255, 255, 255))
        t2_rect = t2.get_rect(center=(r2.centerx, r2.centery))
        screen.blit(t2, t2_rect)
        buttons['trap_card'] = r2

    return buttons
