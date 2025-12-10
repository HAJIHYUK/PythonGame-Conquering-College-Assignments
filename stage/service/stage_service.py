# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import os
import random
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
STAGE_JSON = os.path.join(DATA_DIR, "stages.json")
EPIC_JSON = os.path.join(DATA_DIR, "epic_monsters.json")
SAVE_JSON = os.path.join(DATA_DIR, "stage_save.json")


@dataclass
class StageMonsterInfo:
    stage_id: int
    monster_id: str
    name: str
    hp: int
    attack_power: int
    block: int
    type: str = "normal"
    actions: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class StageEncounter:
    monsters: List[StageMonsterInfo]
    background: str
    has_epic: bool = False


_BG_ALIASES: Dict[str, str] = {
    "classroom": "bg_classroom.png",
    "bg_classroom": "bg_classroom.png",
    "convenience": "bg_convenience.png",
    "convenience_store": "bg_convenience.png",
    "store": "bg_convenience.png",
    "bg_convenience": "bg_convenience.png",
    "lab": "bg_lab.png",
    "final": "bg_lab.png",
    "bg_lab": "bg_lab.png",
}

_DEFAULT_BG_BY_TYPE: Dict[str, str] = {
    "NORMAL": "bg_classroom.png",
    "MID_BOSS": "bg_convenience.png",
    "FINAL_BOSS": "bg_lab.png",
    "REST": "bg_classroom.png",
}


def _resolve_background(value: Optional[str], rtype: str) -> str:
    if value:
        key = value.strip().lower()
        if key.endswith(".png"):
            return value
        if key in _BG_ALIASES:
            return _BG_ALIASES[key]
    return _DEFAULT_BG_BY_TYPE.get(rtype, "bg_classroom.png")


class StageManager:
    total_rounds: int = 10

    def __init__(self, player: Optional[Any] = None) -> None:
        self.player = player
        self.current_round: int = 1
        self._stage_rows: List[Dict[str, Any]] = self._load_stage_rows()
        self._epic_defs: Dict[str, Dict[str, Any]] = self._load_epic_defs()

    def _scaled_stats(self, rno: int) -> Tuple[int, int, int]:
        """
        ❗ 누락되어 있던 함수 — 여기 추가됨
        라운드에 따라 기본 몬스터 HP, 공격력, 방어력 스케일링
        """
        base_hp = 50 + (rno * 25)       # 라운드 숫자 * 25 HP 증가
        base_atk = 10 + (rno * 2)       # 라운드 숫자 * 2 공격 증가
        base_dfn = 5 + (rno * 2)        # 라운드 숫자 * 2 방어 증가
        return base_hp, base_atk, base_dfn

    def _load_stage_rows(self) -> List[Dict[str, Any]]:
        os.makedirs(DATA_DIR, exist_ok=True)
        if os.path.isfile(STAGE_JSON):
            with open(STAGE_JSON, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict) and "rounds" in data:
                    return data["rounds"]
                if isinstance(data, list):
                    return data

        rows: List[Dict[str, Any]] = []
        for i in range(1, self.total_rounds + 1):
            rtype = self._infer_round_type(i)
            rows.append({"round": i, "round_type": rtype})
        return rows

    def _load_epic_defs(self) -> Dict[str, Dict[str, Any]]:
        try:
            if os.path.isfile(EPIC_JSON):
                with open(EPIC_JSON, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    return data
        except Exception:
            pass
        return {}

    def _infer_round_type(self, rno: int) -> str:
        if rno >= self.total_rounds:
            return "FINAL_BOSS"
        if rno == 5:
            return "MID_BOSS"
        return "NORMAL"

    def get_row(self, rno: Optional[int] = None) -> Dict[str, Any]:
        idx = (rno or self.current_round) - 1
        if self._stage_rows and 0 <= idx < len(self._stage_rows):
            return self._stage_rows[idx]
        return {"round": rno or self.current_round}

    def get_round_type(self, rno: Optional[int] = None) -> str:
        row = self.get_row(rno)
        rtype = row.get("round_type")
        if rtype:
            return str(rtype).upper()
        return self._infer_round_type(rno or self.current_round)

    def get_background(self, rno: Optional[int] = None) -> str:
        rtype = self.get_round_type(rno)
        row = self.get_row(rno)
        bg_value = row.get("background") or row.get("bg") or row.get("map")
        return _resolve_background(bg_value, rtype)

    def create_encounter_for_current_round(self) -> StageEncounter:
        rno = self.current_round
        row = self.get_row(rno)
        
        base_actions = row.get("actions", [])
        json_hp = row.get("hp")
        json_atk = row.get("atk")
        json_def = row.get("def")
        
        rtype = self.get_round_type(rno)
        bg = self.get_background(rno)

        monsters: List[StageMonsterInfo] = []
        has_epic = False

        if rtype == "FINAL_BOSS":
            monsters.append(self._make_monster(rno, "professor", "교수님", boss=True, actions=base_actions, hp=json_hp, atk=json_atk, dfn=json_def))
        elif rtype == "MID_BOSS":
            monsters.append(self._make_monster(rno, "mid_boss", "조교님", mid=True, actions=base_actions, hp=json_hp, atk=json_atk, dfn=json_def))
        else:
            # 일반 라운드: 1~3마리 랜덤 생성
            cnt = random.randint(1, 3) 
            for i in range(1, cnt + 1):
                # ID를 유니크하게 생성
                monsters.append(
                    self._make_monster(
                        rno, f"monster_{rno}_{i}", f"전공책 {i}", actions=base_actions, hp=json_hp, atk=json_atk, dfn=json_def
                    )
                )
            
            # 에픽 몬스터 (커피차) 추가 확률 (기존 유지)
            if random.random() < 0.2:
                monsters.insert(0, self._make_epic(rno))
                has_epic = True

        return StageEncounter(monsters=monsters, background=bg, has_epic=has_epic)

    def _make_monster(
        self,
        rno: int,
        monster_id: str,
        name: str,
        boss: bool = False,
        mid: bool = False,
        actions: List[Dict[str, Any]] = None,
        hp: int = None,
        atk: int = None,
        dfn: int = None
    ) -> StageMonsterInfo:
        base_hp, base_atk, base_dfn = self._scaled_stats(rno)

        final_hp = hp if hp is not None else base_hp
        final_atk = atk if atk is not None else base_atk
        final_dfn = dfn if dfn is not None else base_dfn
        
        mtype = "normal"

        if boss:
            if hp is None: final_hp = 1000
            if atk is None: final_atk = 200
            if dfn is None: final_dfn = 200
            mtype = "final_boss"
        elif mid:
            if hp is None: final_hp = 700
            if atk is None: final_atk = 150
            if dfn is None: final_dfn = 150
            mtype = "mid_boss"

        if actions is None:
            actions = [{"type": "attack", "value": 0}]

        return StageMonsterInfo(
            stage_id=rno,
            monster_id=monster_id,
            name=name,
            hp=final_hp,
            attack_power=final_atk,
            block=final_dfn,
            type=mtype,
            actions=actions
        )

    def _make_epic(self, rno: int) -> StageMonsterInfo:
        hp, atk, dfn = self._scaled_stats(rno)
        mtype = "epic"
        scaled_hp = max(1, hp // 10)
        scaled_atk = max(1, atk // 10)

        actions = [
            {"type": "defense", "value": 50},
            {"type": "attack", "value": 0}
        ]

        return StageMonsterInfo(
            stage_id=rno,
            monster_id=f"coffee_truck_{rno}",
            name="커피차",
            hp=scaled_hp,
            attack_power=scaled_atk,
            block=max(0, dfn // 10),
            type=mtype,
            actions=actions
        )

    def reward_for_monster_kill(self, m: StageMonsterInfo) -> Dict[str, Any]:
        base = 10
        if m.type == "epic":
            base = 25
        elif m.type == "mid_boss":
            base = 30
        elif m.type == "final_boss":
            base = 50
        return {"gold": base, "add_card": True}

    def play_rest_roulette(self) -> Dict[str, Any]:
        val = random.randint(10, 30)
        return {"kind": "gold", "value": val}

    def finish_round(self) -> None:
        self.current_round = min(self.current_round + 1, self.total_rounds)
        self._save_progress()

    def _save_progress(self) -> None:
        snap = self.to_dict()
        try:
            os.makedirs(DATA_DIR, exist_ok=True)
            with open(SAVE_JSON, "w", encoding="utf-8") as f:
                json.dump(snap, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def to_dict(self) -> Dict[str, Any]:
        return {
            "player": getattr(self.player, "to_dict", lambda: {})(),
            "stage": {
                "current_round": self.current_round,
                "total_rounds": self.total_rounds,
                "background": self.get_background(self.current_round),
                "round_type": self.get_round_type(self.current_round),
            },
            "save_file": os.path.relpath(SAVE_JSON, start=os.getcwd()),
        }

def on_stage_cleared(manager: StageManager, context: Optional[Dict[str, Any]] = None) -> List[str]:
    return []
