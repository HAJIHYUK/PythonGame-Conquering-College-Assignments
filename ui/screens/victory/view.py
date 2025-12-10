import pygame
import os
from stage.controller.stage_controller import StageController

WIDTH, HEIGHT = 1280, 720
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (80, 120, 255)

class VictoryScreen:
    def __init__(self, screen, stage_controller: StageController, rewards: dict = None):
        self.screen = screen
        self.stage_controller = stage_controller
        self.rewards = rewards or {}
        
        pygame.font.init()
        self.title_font = pygame.font.SysFont("malgungothic", 72)
        self.btn_font = pygame.font.SysFont("malgungothic", 36)
        self.info_font = pygame.font.SysFont("malgungothic", 28)
        
        # 배경 이미지 로드
        self.background_image = None
        self._load_background()

        # 버튼 위치
        self.next_button = pygame.Rect(WIDTH//2 - 150, HEIGHT//2 + 150, 300, 80)
    
    def _load_background(self):
        """배경 이미지 로드"""
        try:
            bg_path = os.path.join(
                os.path.dirname(__file__),
                '../../assets/images/stage_clear_bg.png'
            )
            if os.path.exists(bg_path):
                self.background_image = pygame.image.load(bg_path)
                self.background_image = pygame.transform.scale(self.background_image, (WIDTH, HEIGHT))
        except Exception as e:
            print(f"배경 이미지 로드 실패: {e}")

    def draw(self):
        # 배경 이미지가 있으면 표시, 없으면 기본 배경
        if self.background_image:
            self.screen.blit(self.background_image, (0, 0))
        else:
            self.screen.fill(WHITE)
        
        # 반투명 오버레이 (글씨를 더 잘 보이게)
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(100)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        # 승리 텍스트 (배경 그림자)
        title = self.title_font.render("승리!", True, BLACK)
        shadow = self.title_font.render("승리!", True, (50, 50, 50))
        self.screen.blit(shadow, (WIDTH//2 - title.get_width()//2 + 3, 100 + 3))
        self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))

        # 보상 표시 (배경 박스로 더 잘 보이게)
        y_offset = 200
        if self.rewards:
            # 보상 영역 배경 박스
            reward_box = pygame.Surface((600, 300))
            reward_box.set_alpha(180)
            reward_box.fill((20, 20, 40))  # 어두운 파란색 배경
            self.screen.blit(reward_box, (WIDTH//2 - 300, y_offset - 20))
            
            # 테두리
            pygame.draw.rect(self.screen, (100, 200, 255), 
                           (WIDTH//2 - 300, y_offset - 20, 600, 300), 3)
            
            y_offset += 20
            
            # 골드
            gold = self.rewards.get('gold', 0)
            if gold > 0:
                text = self.info_font.render(f"획득 골드: {gold} G", True, (255, 215, 0))
                self.screen.blit(text, (WIDTH//2 - text.get_width()//2, y_offset))
                y_offset += 50
            
            # 카드
            cards = self.rewards.get('cards', [])
            if cards:
                # 카드 이름 가져오기
                card_names = []
                if self.stage_controller.deck_manager:
                    cm = self.stage_controller.deck_manager.card_manager
                    for cid in cards:
                        c_obj = cm.get_card_by_id(cid)
                        if c_obj: card_names.append(c_obj.name)
                
                cards_str = ", ".join(card_names) if card_names else f"{len(cards)}장"
                text = self.info_font.render(f"획득 카드: {cards_str}", True, (100, 200, 255))
                self.screen.blit(text, (WIDTH//2 - text.get_width()//2, y_offset))
                y_offset += 50
                
            # 아이템
            items = self.rewards.get('items', [])
            if items:
                item_names = {
                    "hp_potion": "체력 포션",
                    "strength_potion": "힘 포션",
                    "shield_potion": "방어 포션",
                    "attack_buff": "공격력 강화권"
                }
                kor_items = [item_names.get(i, i) for i in items]
                text = self.info_font.render(f"획득 아이템: {', '.join(kor_items)}", True, (150, 255, 150))
                self.screen.blit(text, (WIDTH//2 - text.get_width()//2, y_offset))
                y_offset += 50

            # 유물
            relics = self.rewards.get('relics', [])
            if relics:
                relic_names = {
                    "student_id": "학생증",
                    "diploma": "졸업장",
                    "first_prize_coupon": "1등 경품 쿠폰",
                    "exam_archive": "족보",
                    "free_meal_pass": "학식 무료권"
                }
                kor_relics = [relic_names.get(r, r) for r in relics]
                text = self.info_font.render(f"획득 유물: {', '.join(kor_relics)}", True, (255, 150, 255))
                self.screen.blit(text, (WIDTH//2 - text.get_width()//2, y_offset))
                y_offset += 50

        # 버튼 그리기
        pygame.draw.rect(self.screen, BLUE, self.next_button)
        pygame.draw.rect(self.screen, (255, 255, 255), self.next_button, 3)
        btn_text = self.btn_font.render("다음으로", True, WHITE)
        self.screen.blit(btn_text, (
            self.next_button.x + self.next_button.width//2 - btn_text.get_width()//2,
            self.next_button.y + self.next_button.height//2 - btn_text.get_height()//2
        ))

        return self.next_button  # UI 매니저가 버튼 클릭 처리하기 위해 반환

    def handle_click(self, pos) -> str:
        """다음 버튼 클릭 시 다음 화면이 무엇인지 반환"""
        if self.next_button.collidepoint(pos):
            # 승리 처리는 이미 메인 루프에서 완료되었음.
            # 여기서는 단순히 다음 화면(STAGE_SELECT)으로 이동하라는 신호만 보냄.
            return "STAGE_SELECT"
        return ""
