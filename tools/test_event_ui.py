import sys
import os
import pygame

# 프로젝트 루트 경로를 sys.path에 추가 (tools 폴더에서 실행하더라도 동작하도록)
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
sys.path.append(project_root)

from ui.screens.event.view import draw_event_screen

# 색상 상수
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

class MockStageController:
    def __init__(self):
        self.current_event_type = 'roulette'
        self.current_message = "룰렛이 등장했습니다!\n운을 시험해보세요."

    def get_current_event(self):
        return {
            'has_event': True,
            'event_type': self.current_event_type,
            'message': self.current_message
        }
    
    def set_event(self, etype):
        self.current_event_type = etype
        if etype == 'roulette':
            self.current_message = "행운의 룰렛!\n무엇이 나올까요?"
        elif etype == 'rest':
            self.current_message = "안전한 장소입니다.\n잠시 쉬어가세요."
        elif etype == 'trap':
            self.current_message = "앗! 함정입니다!\n조심하세요."
        elif etype == 'devil':
            self.current_message = "수상한 악마가 나타났습니다.\n거래를 제안합니다."

def main():
    pygame.init()
    screen = pygame.display.set_mode((1280, 720))
    pygame.display.set_caption("Event UI Test Tool - Press 1, 2, 3, 4")
    clock = pygame.time.Clock()

    controller = MockStageController()

    running = True
    while running:
        # 이벤트 처리
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    controller.set_event('roulette')
                    print("Changed to ROULETTE")
                elif event.key == pygame.K_2:
                    controller.set_event('rest')
                    print("Changed to REST")
                elif event.key == pygame.K_3:
                    controller.set_event('trap')
                    print("Changed to TRAP")
                elif event.key == pygame.K_4:
                    controller.set_event('devil')
                    print("Changed to DEVIL")

        # 화면 그리기
        screen.fill(BLACK)
        
        # draw_event_screen 호출
        # result_message는 None으로 전달하여 선택 화면을 표시
        draw_event_screen(screen, controller, result_message=None)
        
        # 안내 텍스트 제거 (스크린샷용 깔끔한 화면)
        # font = pygame.font.SysFont("malgungothic", 24)
        # info = font.render(f"[현재: {controller.current_event_type}] 1:룰렛 2:휴식 3:함정 4:악마", True, WHITE)
        # screen.blit(info, (10, 10))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
