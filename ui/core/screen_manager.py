current_screen = None

def set_screen(screen_name):
    global current_screen
    current_screen = screen_name

def get_screen():
    return current_screen
