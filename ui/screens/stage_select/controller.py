# ui/screens/stage_select/controller.py
import pygame

# view.py에서 정의된 버튼 리스트와 동기화 필요
# (view.py에서 draw할 때 STAGE_BUTTONS를 갱신해주어야 함)
STAGE_BUTTONS = []

# 상단 아이콘 위치 (view.py와 좌표 일치해야 함)
RELIC_RECT = pygame.Rect(1030, 15, 80, 80)
SHOP_RECT  = pygame.Rect(1130, 15, 80, 80)

def handle_stage_select_click(x, y, stage_controller=None):
    """
    스테이지 선택 화면 클릭 처리
    """
    # 1. 상점 버튼 클릭
    if SHOP_RECT.collidepoint(x, y):
        return ("GOTO_SHOP", None)

    # 2. 유물 버튼 클릭 (유물 목록 팝업 띄우기 등)
    if RELIC_RECT.collidepoint(x, y):
        return ("SHOW_RELICS", None)

    # 3. 스테이지 버튼 클릭
    if stage_controller:
        current_round = stage_controller.stage_manager.current_round
    else:
        current_round = 1

    for i, rect in enumerate(STAGE_BUTTONS):
        stage_num = i + 1
        if rect.collidepoint(x, y):
            # 이미 클리어한 스테이지(현재 라운드보다 작은 번호)는 클릭 무시
            if stage_num < current_round:
                print(f"스테이지 {stage_num}은 이미 클리어했습니다.")
                return None
            
            # 아직 열리지 않은 스테이지(현재 라운드보다 큰 번호)도 클릭 무시
            if stage_num > current_round:
                print(f"스테이지 {stage_num}은 아직 잠겨있습니다.")
                return None

            # 현재 진행해야 할 스테이지면 선택
            return ("STAGE_SELECTED", stage_num)

    return None
