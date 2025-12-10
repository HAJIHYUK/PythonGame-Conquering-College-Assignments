def handle_final_clear_click(mouse_x, mouse_y, button_rect):
    if button_rect.collidepoint(mouse_x, mouse_y):
        return "EXIT"
    return None
