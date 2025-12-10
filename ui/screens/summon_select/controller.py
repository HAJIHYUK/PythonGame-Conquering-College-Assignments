def handle_selection_click(mx, my, student_rects: list, start_button_rect, stage_ctrl):
    """
    소환수 선택 화면에서 클릭 이벤트를 처리하고 StageController에 키를 전달합니다.
    """
    SUMMON_KEYS = ["STUDENT_A", "STUDENT_B", "STUDENT_C"] # ⭐️ 3개 키 매핑 ⭐️

    # 1. 캐릭터 선택 (3개의 rects 리스트 처리)
    for i, rect in enumerate(student_rects):
        if rect.collidepoint(mx, my) and i < len(SUMMON_KEYS):
            key = SUMMON_KEYS[i]
            stage_ctrl.select_summon(key)
            return ("SELECT", key)
        
    # 2. 전투 시작 버튼 (선택 완료 후)
    if start_button_rect.collidepoint(mx, my):
        return ("START_BATTLE", None)

    return None