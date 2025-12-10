# stage/model/stage_player_model.py  ← 전체 교체

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

# 세트 효과 계산을 위해 전체 유물 목록을 참조
try:
    from stage.model.relic_model import all_relic_keys
except Exception:  # 런타임 환경에 따라 stage 패키지가 없을 수도 있어서 방어
    def all_relic_keys() -> List[str]:
        return []


@dataclass
class StagePlayer:
    """
    스테이지(라운드 1~10) 전체를 통틀어 유지되는 플레이어의 메타 상태.

    - attack_power : 기본 공격력
    - defense      : 기본 방어력
    - gold         : 골드
    - extra_lives  : 목숨(부활권) 개수
    - base_max_mp  : 기본 최대 MP
    - mp_override_max        : 에너지 드링크 사용 시 임시 최대 MP
    - mp_override_rounds_left: 에너지 드링크 효과가 남은 라운드 수
    - max_hp / hp            : 체력 정보
    - deck         : 현재 보유중인 카드 ID 리스트
    - inventory    : 상점/아이템 인벤토리(키-수량)
    - relics       : 소지 유물 키 리스트
    - card_mp_cost_reduction : 모든 카드 MP 사용량 감소치(1이면 -1)
    """
    attack_power: int = 10
    defense: int = 10
    gold: int = 0
    extra_lives: int = 0

    base_max_mp: int = 10
    mp_override_max: int = 0
    mp_override_rounds_left: int = 0

    # 체력 정보 명시적 추가 (Battle 모듈 연동용)
    max_hp: int = 100
    hp: int = 100

    deck: List[str] = field(default_factory=list)
    inventory: Dict[str, int] = field(default_factory=dict)
    relics: List[str] = field(default_factory=list)

    # 1등 경품 쿠폰 효과: 모든 카드 MP 사용량 감소
    card_mp_cost_reduction: int = 0

    def __post_init__(self):
        """객체 생성 후 초기화 로직"""
        # 덱이 비어있으면 기본 덱 지급 (10장)
        if not self.deck:
            self.deck = []
            self.deck.extend(["c001"] * 5)  # 벼락치기
            self.deck.extend(["c003"] * 3)  # 밤샘 공부
            self.deck.extend(["c006"] * 2)  # 복습

        # 기본 아이템 지급
        if not self.inventory:
            self.inventory = {
                "hp_potion": 1,
                "strength_potion": 1,
                "shield_potion": 1
            }

    # ---- 카드/덱 편의 함수 ----
    def set_deck(self, deck_ids: List[str]) -> None:
        """플레이어가 가진 카드 리스트를 통째로 설정"""
        self.deck = list(deck_ids)

    def has_card(self, card_id: str) -> bool:
        return card_id in self.deck

    # ---- 인벤토리 편의 함수 ----
    def add_item(self, key: str, amount: int = 1) -> None:
        """
        인벤토리에 아이템을 추가한다. (음수 amount는 사용/소모에 해당)
        """
        if key not in self.inventory:
            self.inventory[key] = 0
        self.inventory[key] += amount
        if self.inventory[key] <= 0:
            self.inventory.pop(key, None)

    def get_item_count(self, key: str) -> int:
        return self.inventory.get(key, 0)

    def use_item(self, key: str, amount: int = 1) -> bool:
        """
        아이템 사용 시 호출.
        - 충분한 개수가 있으면 True, 아니면 False
        """
        if self.get_item_count(key) < amount:
            return False
        self.inventory[key] -= amount
        if self.inventory[key] <= 0:
            self.inventory.pop(key, None)
        return True

    # ---- 유물 관련 ----
    def has_relic(self, relic_key: str) -> bool:
        return relic_key in self.relics

    def _apply_individual_relic_effect(self, key: str) -> None:
        """
        개별 유물 효과를 스탯에 반영.
        - 기존 유물
          * free_meal_pass : 최대 HP +20 (영구) (획득 시 체력도 최대치로 회복)
          * exam_archive   : base_max_mp +2
        - 신규 유물
          * student_id           : 방어력 +10
          * diploma              : 공격력 +10
          * first_prize_coupon   : card_mp_cost_reduction +1 (모든 카드 MP -1 효과)
        """
        if key == "free_meal_pass":
            # 학식 무료 이용권: 최대 체력 20 증가 + 체력 전부 회복
            self.max_hp += 20
            self.hp = self.max_hp
        elif key == "exam_archive":
            self.base_max_mp += 2
        elif key == "student_id":
            self.defense += 10
        elif key == "diploma":
            self.attack_power += 10
        elif key == "first_prize_coupon":
            # 카드 시스템이 이 값을 참고해서 MP 사용량을 -card_mp_cost_reduction 만큼 줄이면 됨
            self.card_mp_cost_reduction += 1

    def _apply_set_effects_if_needed(self) -> None:
        """
        세트 효과 적용:
        1) 학생증 + 졸업장 둘 다 보유 시: 방어력 추가 +10
        2) 모든 유물(ALL_RELICS) 보유 시:
           공격력/방어력/최대 HP/기본 최대 MP 10% 증가
        """
        keys = set(self.relics)

        # 1) 학생증 + 졸업장 세트 효과
        if "student_id" in keys and "diploma" in keys:
            # 이 함수는 새로운 유물이 추가될 때만 호출되므로, 중복 적용 문제 없음
            self.defense += 10

        # 2) 전체 유물 풀세트 효과
        all_keys = all_relic_keys()
        if all_keys and all(k in keys for k in all_keys):
            # 한 번만 적용됨 (마지막 유물을 획득하는 순간)
            for attr in ("attack_power", "defense", "max_hp", "base_max_mp"):
                val = getattr(self, attr, 0)
                boosted = int(val * 1.10)  # 10% 증가, 소수점 버림
                if boosted <= 0:
                    boosted = 1
                setattr(self, attr, boosted)
            # 체력은 최대치로 회복
            self.hp = self.max_hp

    def add_relic(self, relic: Any) -> bool:
        """
        유물을 플레이어에게 부여.
        - relic은 'RelicDef' 객체이거나 문자열 키일 수 있음.
        - 이미 가진 유물이면 False, 새로 추가되면 True.
        """
        key = getattr(relic, "key", str(relic))
        if key in self.relics:
            return False

        # 실제 보유 목록에 추가
        self.relics.append(key)

        # 개별 유물 효과 반영
        self._apply_individual_relic_effect(key)

        # 세트 효과 체크 및 적용
        self._apply_set_effects_if_needed()

        return True

    # grant_relic 이름도 함께 제공(다른 모듈에서 이 이름을 쓸 수 있으므로)
    def grant_relic(self, relic: Any) -> bool:
        return self.add_relic(relic)

    # ---- 직렬화(저장용) ----
    def to_dict(self) -> Dict[str, Any]:
        return {
            "attack_power": self.attack_power,
            "defense": self.defense,
            "gold": self.gold,
            "extra_lives": self.extra_lives,
            "base_max_mp": self.base_max_mp,
            "mp_override_max": self.mp_override_max,
            "mp_override_rounds_left": self.mp_override_rounds_left,
            "max_hp": self.max_hp,
            "hp": self.hp,
            "deck": list(self.deck),
            "inventory": dict(self.inventory),
            "relics": list(self.relics),
            "card_mp_cost_reduction": self.card_mp_cost_reduction,
        }
