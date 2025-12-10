# ui/screens/relic/controller.py

def handle_relic_click(mx, my, close_rect):
    if close_rect.collidepoint(mx, my):
        return "CLOSE"
    return None
