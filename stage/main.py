# =========================
# main.py
#  - 저장무시/강제 1~10라운드 실행
#  - 에픽(커피차) 등장 문구: "스테이지에 에픽 몬스터 등장!"
#  - 상점 관련 이벤트 문구는 출력에서 필터링
#  - player None 안전장치
#  - 몬스터 처치 시 유물 드랍 + 세트 효과(StagePlayer 쪽에서 처리)
# =========================
import random
from typing import List, Dict, Any

from service.stage_service import StageManager, on_stage_cleared
from model.relic_model import get_relic_drop_table, get_relic_by_key



def _ensure_player(mgr: StageManager) -> None:
    """
    StageManager.player 가 None 이거나 gold/extra_lives/relics/deck 속성이 없을 때
    임시 기본값을 채워준다.
    실제 전체 게임에서는 StageManager 안에서 제대로 된 player 가 세팅될 거라
    여기서는 '없을 때만' 최소한의 값만 넣어준다.
    """
    player = getattr(mgr, "player", None)

    # player 자체가 없으면 더미 객체 하나 생성
    if player is None:

        class _DummyPlayer:
            def __init__(self) -> None:
                self.gold: int = 0
                self.extra_lives: int = 0
                self.relics: list = []
                self.deck: list = []

            def add_relic(self, relic) -> None:
                # RelicDef 이든 key든 일단 그대로 보관
                key = getattr(relic, "key", relic)
                self.relics.append(key)

        mgr.player = _DummyPlayer()
        return

    # player 객체는 있는데 필요한 속성이 비어 있을 때만 기본값 채워줌
    if not hasattr(player, "gold"):
        player.gold = 0
    if not hasattr(player, "extra_lives"):
        player.extra_lives = 0
    if not hasattr(player, "relics"):
        player.relics = []
    if not hasattr(player, "deck"):
        player.deck = []


def _print_encounter(rno: int, rtype: str, bg: str, monsters: List[Any]) -> None:
    print("=" * 60)
    print(f"[ROUND {rno}] 타입={rtype} | 배경={bg}")
    print("- 몬스터 목록 -")
    for m in monsters:
        print(
            f"  - {getattr(m, 'name', '?')} "
            f"(HP={getattr(m, 'hp', '?')}, "
            f"ATK={getattr(m, 'attack_power', '?')}, "
            f"DEF={getattr(m, 'block', '?')}, "
            f"TYPE={getattr(m, 'type', '?')})"
        )


def _print_debug_hud(mgr: StageManager) -> None:
    _ensure_player(mgr)

    print("\n=== [DEBUG HUD] ===")
    print(
        f"라운드: {mgr.current_round}/10 | "
        f"골드: {mgr.player.gold} | 목숨: {mgr.player.extra_lives}"
    )
    relic_keys = [getattr(r, "key", r) for r in getattr(mgr.player, "relics", [])]
    print(f"유물 : {relic_keys if relic_keys else '없음'}")
    deck = getattr(mgr.player, "deck", [])
    print(f"덱   : {len(deck)}장 -> {deck if deck else '[]'}")
    print(f"지도 : 현재 {mgr.current_round}라운드, 배경={mgr.get_background()}")
    print("=" * 60)


def run_one_round(mgr: StageManager) -> None:
    _ensure_player(mgr)

    rno = mgr.current_round
    rtype = mgr.get_round_type()

    if rtype == "REST":
        res = mgr.play_rest_roulette()
        print(f"- 휴식: 룰렛 결과 -> {res}")
    else:
        enc = mgr.create_encounter_for_current_round()
        bg = mgr.get_background()  # 배경은 매니저에서 조회

        # --- 에픽(커피차) 감지 & 문구 출력 ---
        has_epic = False
        for m in enc.monsters:
            if getattr(m, "type", "") == "epic":
                has_epic = True
                break

        if has_epic:
            print("스테이지에 에픽 몬스터 등장!")

        _print_encounter(rno, rtype, bg, enc.monsters)

        # 전투 보상 처리 -------------------------------------------
        total_gold = 0
        gained_relics: List[Any] = []

        for m in enc.monsters:
            # 골드 보상
            reward: Dict[str, Any] = mgr.reward_for_monster_kill(m)
            total_gold += reward.get("gold", 0)

            # 유물 드랍 처리
            mtype = getattr(m, "type", "")
            table = get_relic_drop_table(mtype)
            if not table:
                continue

            # 이미 가진 유물은 건너뛰기
            owned = set(getattr(mgr.player, "relics", []))

            for relic_key, rate in table.items():
                if relic_key in owned:
                    continue
                if rate <= 0:
                    continue

                # 0.0 ~ 1.0 사이 확률
                if random.random() < rate:
                    relic_def = get_relic_by_key(relic_key)
                    if relic_def is not None:
                        gained_relics.append(relic_def)
                        # 한 몬스터가 여러 유물을 한 번에 주는 것도 허용
                        # (원하지 않으면 여기서 break 해주면 됨)

        # 골드는 player.gold 에 누적
        mgr.player.gold += total_gold

        # 유물 실제 지급 (StagePlayer.add_relic 안에서 세트 효과까지 처리)
        if gained_relics:
            for r in gained_relics:
                if hasattr(mgr.player, "add_relic"):
                    mgr.player.add_relic(r)
                else:
                    # 더미 플레이어 등: key 만 넣어둔다
                    key = getattr(r, "key", r)
                    getattr(mgr.player, "relics", []).append(key)

        print(
            f"- 전투 종료 : 획득 골드 = {total_gold}, "
            f"유물 = {len(gained_relics) if gained_relics else '없음'}"
        )

    # 라운드 종료 이벤트 ------------------------------------------
    msgs = on_stage_cleared(mgr)
    for msg in msgs:
        # 상점은 항상 이용가능하게 설계했으니
        # on_stage_cleared 에서 오는 '상점 사용 가능...' 문구는 출력하지 않는다.
        if "상점 사용 가능" in msg:
            continue

        # 최종 보스 관련 문구가 들어있으면, 상점 안내 떼고
        # 간단한 문장으로만 출력 (지금 on_stage_cleared 에서는 안 쓰지만 혹시 대비)
        if "최종 보스를 처치했습니다" in msg:
            clean = "보스를 처치했습니다."
        else:
            clean = msg

        # 이미 '이벤트:' prefix 가 붙어 있으면 제거해서 중복 방지
        if clean.startswith("이벤트:"):
            clean = clean[len("이벤트:") :].lstrip()

        print(f"- [이벤트]: {clean}")

    # 라운드 마무리
    mgr.finish_round()


def run_all_rounds() -> None:
    mgr = StageManager()
    _ensure_player(mgr)

    total = getattr(mgr, "total_rounds", 10) or 10
    print(f"[STAGE START] 저장상태 무시: 1 ~ {total} 라운드 강제 실행")

    for r in range(1, total + 1):
        mgr.current_round = r
        run_one_round(mgr)
        _print_debug_hud(mgr)

    print("=== 스테이지 전체 종료 ===")


if __name__ == "__main__":
    run_all_rounds()
