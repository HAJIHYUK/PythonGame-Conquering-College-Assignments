def handle_battle_ui_click(mx, my, card_rects, end_turn_rect, draw_button, item_rects, monster_rects, relic_rects=None, popup_buttons=None):
    """
    배틀 화면에서 클릭한 요소를 감지하는 함수
    """
    # --- 팝업 버튼 처리 (아이템 사용 확인 등) ---
    if popup_buttons:
        if 'confirm_btn' in popup_buttons and popup_buttons['confirm_btn'].collidepoint(mx, my):
            return ("POPUP_CONFIRM", None)
        if 'cancel_btn' in popup_buttons and popup_buttons['cancel_btn'].collidepoint(mx, my):
            return ("POPUP_CANCEL", None)
        
        # 팝업이 떠있으면 배경 클릭 무시 (모달 효과)
        return None

    # print(f"[UI DEBUG] Click at ({mx}, {my}), Items: {len(item_rects)}")

    # --- 몬스터 클릭 ---
    for i, rect in enumerate(monster_rects):
        if rect and rect.collidepoint(mx, my):
            return ("MONSTER", i)

    # --- 카드 클릭 ---
    for i, rect in enumerate(card_rects):
        if rect.collidepoint(mx, my):
            return ("CARD", i)

    # --- 아이템 클릭 ---
    for idx, rect in enumerate(item_rects):
        if rect.collidepoint(mx, my):
            return ("ITEM", idx)

    # --- 유물 클릭 ---
    if relic_rects:
        for idx, rect in enumerate(relic_rects):
            if rect.collidepoint(mx, my):
                return ("RELIC", idx)

    # --- 드로우 버튼 ---
    if draw_button.collidepoint(mx, my):
        return ("DRAW", None)

    # --- 턴 종료 버튼 ---
    if end_turn_rect.collidepoint(mx, my):
        return ("END_TURN", None)

    return None
