import json, os
from dataclasses import dataclass

# --- 타입 상수 ---
MONSTER_TEXTBOOK = "TEXTBOOK"
MONSTER_MID_BOSS = "MID_BOSS"
MONSTER_FINAL_BOSS = "FINAL_BOSS"

class RoundType(str):
    NORMAL = "NORMAL"
    REST = "REST"
    MID_BOSS = "MID_BOSS"
    FINAL_BOSS = "FINAL_BOSS"

# --- 데이터 경로 ---
BASE_DIR = os.path.dirname(os.path.dirname(__file__))   # .../stage
DATA_DIR = os.path.join(BASE_DIR, "data")
STAGES_JSON = os.path.join(DATA_DIR, "stages.json")

# --- 캐시 ---
_ROUNDS_CACHE: list[dict] | None = None

def _load_rounds() -> list[dict]:
    global _ROUNDS_CACHE
    if _ROUNDS_CACHE is None:
        with open(STAGES_JSON, "r", encoding="utf-8") as f:
            data = json.load(f)
        _ROUNDS_CACHE = data["rounds"]
    return _ROUNDS_CACHE

def get_total_rounds() -> int:
    return len(_load_rounds())

def get_stage_info(round_no: int) -> dict:
    for r in _load_rounds():
        if r["id"] == round_no:
            return r
    raise ValueError(f"round {round_no} not found in stages.json")

def get_round_type(round_no: int) -> str:
    info = get_stage_info(round_no)
    # JSON은 "round_type": "NORMAL/REST/MID_BOSS/FINAL_BOSS"
    return info.get("round_type", RoundType.NORMAL)

def get_background_for_round(round_no: int) -> str:
    return get_stage_info(round_no)["bg"]
