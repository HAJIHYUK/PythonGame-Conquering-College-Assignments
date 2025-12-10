# ui/screens/battle/effects.py

import pygame

class AttackEffect:
    """
    단일 공격 이펙트 (타격 시 번쩍이는 효과)
    """
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.timer = 0
        self.max_time = 20  # 이펙트 지속 시간 (프레임 수)
        self.finished = False # 이펙트가 끝났는지 확인하는 플래그

    def update(self):
        """매 프레임마다 상태 업데이트"""
        self.timer += 1
        if self.timer >= self.max_time:
            self.finished = True

    def draw(self, screen):
        """화면에 이펙트 그리기"""
        if self.finished:
            return

        # 진행률 (0.0 ~ 1.0)
        progress = self.timer / self.max_time
        
        # 1. 붉은색 원이 퍼지는 효과
        radius = 20 + 100 * progress  # 점점 커짐
        width = int(10 * (1 - progress)) # 점점 얇아짐
        
        # 투명도 적용을 위한 임시 표면 생성
        effect_surface = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        alpha = int(255 * (1 - progress)) # 점점 투명해짐
        
        # 원 그리기
        color = (255, 50, 50, alpha)
        pygame.draw.circle(effect_surface, color, (radius, radius), int(radius), width)
        
        # 2. 중앙 타격 십자 ('X' 모양)
        line_len = 50 * (1 - progress)
        center = radius
        pygame.draw.line(effect_surface, color, (center - line_len, center - line_len), (center + line_len, center + line_len), 5)
        pygame.draw.line(effect_surface, color, (center + line_len, center - line_len), (center - line_len, center + line_len), 5)

        # 화면에 합성 (중심 좌표 기준)
        screen.blit(effect_surface, (self.x - radius, self.y - radius))

class EffectManager:
    """
    모든 이펙트를 관리하는 관리자 클래스
    """
    def __init__(self):
        self.effects = []

    def add_effect(self, x, y):
        """새로운 공격 이펙트 추가"""
        self.effects.append(AttackEffect(x, y))

    def update(self):
        """모든 이펙트 업데이트 및 종료된 것 제거"""
        # 끝난 이펙트는 리스트에서 제외 (리스트 컴프리헨션)
        self.effects = [e for e in self.effects if not e.finished]
        
        for e in self.effects:
            e.update()

    def draw(self, screen):
        """모든 이펙트 그리기"""
        for e in self.effects:
            e.draw(screen)