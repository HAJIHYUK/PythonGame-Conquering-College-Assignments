import random
from dataclasses import dataclass

@dataclass
class RouletteResult:
    kind: str
    value: int | None = None

ROULETTE_KINDS = [
    "extra_life",
    "heal_hp",
    "gold",
    "attack_power_up",
    "defense_up",
]

def spin_roulette() -> RouletteResult:
    """
    휴식 라운드에서 룰렛 한 번 돌렸을 때 결과를 반환합니다.
    - extra_life          : 목숨 +1
    - heal_hp             : 50~100 사이 랜덤 회복
    - gold                : 10~20 사이 랜덤 골드
    - attack_power_up     : 30~50 사이 랜덤 공격력 증가
    - defense_up          : 30~50 사이 랜덤 방어력 증가
    """
    kind = random.choice(ROULETTE_KINDS)

    if kind == "extra_life":
        return RouletteResult(kind=kind, value=1)
    if kind == "heal_hp":
        return RouletteResult(kind=kind, value=random.randint(50, 100))
    if kind == "gold":
        return RouletteResult(kind=kind, value=random.randint(10, 20))
    if kind == "attack_power_up":
        return RouletteResult(kind=kind, value=random.randint(30, 50))
    if kind == "defense_up":
        return RouletteResult(kind=kind, value=random.randint(30, 50))

    # 이론상 도달하지 않음
    return RouletteResult(kind="none", value=0)
