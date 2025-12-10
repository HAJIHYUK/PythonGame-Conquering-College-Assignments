# ui/screens/event/controller.py

def handle_event_click(mx, my, buttons):
    """
    이벤트 화면 클릭 처리
    """
    for key, rect in buttons.items():
        if rect.collidepoint(mx, my):
            return key # 'option_1', 'option_2', 'continue' 등
    return None
