import pygame

WIDTH, HEIGHT = 1280, 720
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

class DefeatScreen:
    def __init__(self, screen):
        self.screen = screen
        pygame.font.init()
        self.font = pygame.font.SysFont("malgungothic", 72)

    def draw(self):
        self.screen.fill(WHITE)
        text = self.font.render("패배...", True, BLACK)
        self.screen.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 - 50))

    def handle_click(self, pos):
        # 필요하면 나중에 메인 메뉴로 이동 버튼 만들어도 됨
        return ""
