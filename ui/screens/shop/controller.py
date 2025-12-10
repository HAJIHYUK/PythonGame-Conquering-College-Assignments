# ui/screens/shop/controller.py

def handle_shop_click(mx, my, ui_elements):
    """
    상점 화면 클릭 처리
    ui_elements: {'buttons': {name: Rect}, 'cards': [{'rect': Rect, 'instance_id': int}, ...]}
    """
    print(f"[DEBUG] Shop Click at ({mx}, {my})")
    
    # 1. 버튼 클릭 확인
    buttons = ui_elements.get('buttons', {})
    for key, rect in buttons.items():
        if rect.collidepoint(mx, my):
            print(f"  -> Collided with button: {key} {rect}")
            return (key, None)

    # 2. 카드 클릭 확인 (리스트)
    cards = ui_elements.get('cards', [])
    for card_info in cards:
        if card_info['rect'].collidepoint(mx, my):
            print(f"  -> Collided with card: {card_info['instance_id']}")
            return ("card_select", card_info['instance_id'])

    return (None, None)
