# test/controller_test.py

import sys
import os
import traceback

current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(current_dir)
sys.path.append(root_dir)

print(f"--- [TEST] 프로젝트 루트: {root_dir} ---")

try:
    # 컨트롤러 임포트
    from stage.controller.stage_controller import StageController
    from battle.controller.battle_controller import BattleController
    
    # 검증을 위한 내부 모듈 임포트
    from card.data.Card_Loading import CardManager

    print("--- [TEST] 컨트롤러 Import 성공 ---")

    def print_separator(title):
        print(f"\n{'='*40}\n {title}\n{'='*40}")

    def run_controller_scenario():
        print_separator("🎮 [Controller] 게임 시뮬레이션 시작")
        
        # 1. 게임 시작 (메인 화면 -> 시작 버튼 클릭)
        stage_ctrl = StageController()
        stage_ctrl.start_game()
        
        # 초기 상태 확인
        player_stat = stage_ctrl.get_player_status()
        print(f"플레이어 초기 상태: HP {player_stat['hp']}, Gold {player_stat['gold']}")
        assert player_stat['hp'] == 100, "초기 체력은 100이어야 합니다."

        # =================================================================
        # [스테이지 1] 전투
        # =================================================================
        print_separator("⚔️ [스테이지 1] 전투 시작")
        
        # 1-1. 라운드 정보 가져오기
        round_info = stage_ctrl.get_current_round_info()
        print(f"현재 라운드: {round_info['round_no']} ({round_info['round_type']})")
        monster_info = round_info['monster_info']
        
        # 1-2. 전투 컨트롤러 생성 및 시작
        battle_ctrl = BattleController()
        # ⭐️ 중요: deck_manager를 넘겨줘야 함!
        battle_ctrl.start_new_battle(stage_ctrl.player, [monster_info], stage_ctrl.deck_manager)
        
        # 1-3. 전투 진행 (카드 클릭)
        print("\n>> 플레이어 턴: 공격 카드 사용")
        
        # 손패 확인 (UI가 하는 일)
        hand_cards = battle_ctrl.get_hand_cards_info()
        attack_idx = -1
        for i, card in enumerate(hand_cards):
            if card['card_type'] == 'attack':
                attack_idx = i
                print(f"   -> {i}번 카드 '{card['name']}' (공격력 {card['power']}) 선택")
                break
        
        if attack_idx != -1:
            battle_ctrl.on_card_click(attack_idx)
        
        # 로그 확인
        print(f"   [로그] {battle_ctrl.get_recent_logs(1)}")

        # 1-4. 턴 종료
        print("\n>> 턴 종료")
        battle_ctrl.on_end_turn_click()
        print(f"   [로그] {battle_ctrl.get_recent_logs(1)}")
        
        # 플레이어 체력 확인 (맞았는지)
        p_info = battle_ctrl.get_player_info()
        print(f"   -> 1턴 후 체력: {p_info['hp']}")
        assert p_info['hp'] < 100, "몬스터에게 맞아서 체력이 줄어야 합니다."

        # 1-5. 전투 승리 처리 (강제)
        print("\n>> 전투 승리!")
        # 실제로는 몬스터 HP가 0이 될 때까지 반복해야 하지만, 테스트를 위해 결과만 처리
        stage_ctrl.player.hp = p_info['hp'] # 전투 결과 반영
        stage_ctrl.finish_battle(is_win=True) # 보상 지급 및 라운드 종료
        
        # 보상 확인
        player_stat = stage_ctrl.get_player_status()
        print(f"   -> 보상 후 Gold: {player_stat['gold']}")
        assert player_stat['gold'] > 50, "전투 승리 보상으로 골드가 늘어야 합니다."


        # =================================================================
        # [스테이지 2] 다시 전투 (라운드 변경 확인)
        # =================================================================
        print_separator("⚔️ [스테이지 2] 전투 시작")
        
        round_info = stage_ctrl.get_current_round_info()
        print(f"현재 라운드: {round_info['round_no']}")
        assert round_info['round_no'] == 2, "라운드가 2로 증가해야 합니다."
        
        # (전투 스킵 - 바로 승리 처리)
        stage_ctrl.player.gold += 100 # 돈 넉넉히
        stage_ctrl.finish_battle(is_win=True)


        # =================================================================
        # [스테이지 3] 상점 이용 (강화 & 포션) -> 여기가 핵심!
        # =================================================================
        print_separator("🛒 [스테이지 3] 상점 이용 (강화 테스트)")
        
        # 3-1. 포션 구매
        msg = stage_ctrl.buy_potion()
        print(f"   -> 포션 구매: {msg}")
        
        # 3-2. 카드 강화
        # 덱 리스트 가져오기
        deck_list = stage_ctrl.get_deck_list()
        target_card = deck_list[0] # 첫 번째 카드 선택
        print(f"   -> 강화 전: '{target_card['name']}' (Power: {target_card['power']}, Mod: {target_card['modifier']})")
        
        msg = stage_ctrl.upgrade_card(target_card['instance_id'])
        print(f"   -> 강화 시도: {msg}")
        
        # 강화 결과 확인 (DeckManager 내부 데이터)
        deck_list_after = stage_ctrl.get_deck_list()
        target_card_after = deck_list_after[0]
        print(f"   -> 강화 후: '{target_card_after['name']}' (Mod: {target_card_after['modifier']})")
        
        assert target_card_after['modifier'] > target_card['modifier'], "강화 배율이 증가해야 합니다."
        
        # 라운드 넘기기 (상점 이용 끝)
        stage_ctrl.stage_manager.finish_round()


        # =================================================================
        # [스테이지 4] 강화 적용 확인 전투
        # =================================================================
        print_separator("🔥 [스테이지 4] 강화 적용 확인 전투")
        
        round_info = stage_ctrl.get_current_round_info()
        battle_ctrl = BattleController()
        
        # ⭐️ 여기서 강화된 deck_manager가 잘 넘어가는지가 관건!
        battle_ctrl.start_new_battle(stage_ctrl.player, [round_info['monster_info']], stage_ctrl.deck_manager)
        
        # 손패 확인
        hand_cards = battle_ctrl.get_hand_cards_info()
        
        # 강화된 카드 찾기
        upgraded_found = False
        for card in hand_cards:
            # 이름이 같고 파워가 기본 파워보다 높으면 강화된 것
            # (원래는 instance_id로 찾아야 정확하지만 UI용 데이터엔 ID가 없을 수 있음)
            # 여기서는 첫 번째 카드를 강화했으므로, 그 카드가 손패에 있다면 파워를 확인
            if card['name'] == target_card['name']:
                print(f"   -> 손패 카드 '{card['name']}': 표시 공격력 {card['power']}")
                if card['power'] > target_card['power']:
                    upgraded_found = True
                    print("      ✅ 강화된 데미지가 UI에 정상적으로 표시됩니다!")
        
        if not upgraded_found:
            print("   (주의: 첫 손패에 강화된 카드가 안 잡혔을 수 있습니다. 덱 셔플 랜덤성)")
            
        print("\n🏆 컨트롤러 통합 테스트 완료!")

    # 실행
    run_controller_scenario()

except ImportError as e:
    print("\n!!! [치명적 오류] 모듈 Import 실패.")
    print(e)
except Exception as e:
    print(f"\n!!! [테스트 실패] {e}")
    traceback.print_exc()
