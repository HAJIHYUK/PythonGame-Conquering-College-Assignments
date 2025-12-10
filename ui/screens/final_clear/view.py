import pygame

class FinalClearScreen:
    def __init__(self, screen):
        self.screen = screen
        self.font_big = pygame.font.SysFont("malgungothic", 80, bold=True)
        self.font_small = pygame.font.SysFont("malgungothic", 40)
        self.button_rect = pygame.Rect(540, 500, 200, 80)

    def draw(self):
        # 배경 반투명
        overlay = pygame.Surface((1280, 720))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        # 메인 텍스트
        text = self.font_big.render("과제 제출!!", True, (255, 230, 120))
        rect = text.get_rect(center=(640, 300))
        self.screen.blit(text, rect)

        # 확인 버튼
        pygame.draw.rect(self.screen, (80, 150, 255), self.button_rect, border_radius=20)
        pygame.draw.rect(self.screen, (255, 255, 255), self.button_rect, 4, border_radius=20)

        btn_text = self.font_small.render("제출 완료", True, (255, 255, 255))
        btn_rect = btn_text.get_rect(center=self.button_rect.center)
        self.screen.blit(btn_text, btn_rect)
