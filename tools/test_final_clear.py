import sys
import os

# 프로젝트 루트 경로를 sys.path에 추가 (패키지 import 문제 방지)
ROOT = os.path.dirname(os.path.dirname(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from stage.controller.stage_controller import StageController


def test_round(rno):
    sc = StageController()
    sc.start_game()
    # 직접 현재 라운드를 설정
    sc.stage_manager.current_round = rno
    print(f"--- Testing cleared round set to {rno} ---")
    rewards = sc.finish_battle(is_win=True)
    cleared = rewards.get('cleared_round_no')
    total = sc.stage_manager.total_rounds
    print(f"rewards['cleared_round_no'] = {cleared}")
    print(f"stage_manager.total_rounds = {total}")
    print("final clear?", bool(cleared is not None and int(cleared) >= int(total)))
    print()

if __name__ == '__main__':
    test_round(9)
    test_round(10)
