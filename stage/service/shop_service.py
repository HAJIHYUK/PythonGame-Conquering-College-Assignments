import random

from stage.model.stage_player_model import StagePlayer

# ✅ 유물 상수는 relic_model에서
from stage.model.relic_model import (
    RELIC_FREE_MEAL,
    RELIC_EXAM_ARCHIVE,
)

SHOP = {
    "life_ticket":   {"name": "목숨 1개",      "price": 50},
    "hp_potion_50":  {"name": "HP 포션(50)",  "price": 50},
    "energy_drink":  {"name": "에너지 드링크", "price": 10},
    "relic_random":  {"name": "랜덤 유물",     "price": 100},
}

ALL_RELICS = [RELIC_FREE_MEAL, RELIC_EXAM_ARCHIVE]

def buy_item(player: StagePlayer, key: str) -> bool:
    item = SHOP.get(key)
    if not item: return False
    if player.gold < item["price"]: return False

    player.gold -= item["price"]

    if key == "life_ticket":
        player.extra_lives += 1
        return True

    if key == "relic_random":
        return grant_random_relic(player)

    # 즉시 사용 X → 인벤토리에 저장
    player.add_item(key, 1)
    return True

def grant_random_relic(player: StagePlayer) -> bool:
    pool = [r for r in ALL_RELICS if r not in player.relics]
    if not pool:
        return False
    return player.grant_relic(random.choice(pool))

# 전투 전/중 아이템 사용(버튼 연결)
def use_inventory_item(player: StagePlayer, key: str) -> bool:
    if not player.use_item(key, 1):
        return False
    if key == "hp_potion_50":
        # 실제 HP 모델에 맞춰 UI 쪽에서 처리(hook)
        pass
    elif key == "energy_drink":
        player.mp_override_max = 10
        player.mp_override_rounds_left = 2
    return True
