SHOP_ITEMS = {
    "life_ticket": {
        "name": "목숨 1개 보호권",
        "price": 50,
        "description": "플레이어 사망 시 최대 체력으로 부활",
        "effect": "extra_life",
    },
    "choco_bar": {
        "name": "초코바",
        "price": 5,
        "description": "플레이어 체력 50 회복",
        "effect": "heal_50",
    },
    "energy_drink": {
        "name": "에너지 드링크",
        "price": 10,
        "description": "2라운드 동안 플레이어 최대 MP를 10으로 고정",
        "effect": "energy_drink_2round_mp10",
    },
    "card_change": {
        "name": "카드 교체",
        "price": 5,
        "description": "지정한 카드 1장을 기존 카드 풀 중에서 랜덤 1장으로 교체",
        "effect": "card_change_random",
    },
    "relic_random": {
        "name": "랜덤 유물",
        "price": 100,
        "description": "보유하지 않은 유물 중 1개를 균등 확률로 획득",
        "effect": "relic_random",
    },
    # --- 추가된 포션들 ---
    "hp_potion": {
        "name": "체력 포션",
        "price": 20,
        "description": "체력을 20 회복합니다.",
        "effect": "heal_20",
    },
    "strength_potion": {
        "name": "힘의 포션",
        "price": 30,
        "description": "전투 동안 공격력이 2 증가합니다.",
        "effect": "strength_2",
    },
    "shield_potion": {
        "name": "방어 포션",
        "price": 20,
        "description": "방어도 10을 즉시 얻습니다.",
        "effect": "block_10",
    },
}
