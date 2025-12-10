# test/controller_full_test.py

import sys
import os
import traceback

current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(current_dir)
sys.path.append(root_dir)

print(f"--- [TEST] 프로젝트 루트: {root_dir} ---")

try:
    from stage.controller.stage_controller import StageController
    from battle.controller.battle_controller import BattleController
    from card.data.Card_Loading import CardManager
    
    print("--- [TEST] 컨트롤러 Import 성공 ---")

    def print_separator(title):
        print(f"\n{'='*50}\n {title}\n{'='*50}")

    def run_full_scenario():
        print_separator("🎮 [FULL SCENARIO] 컨트롤러 완벽 검증 시작")
        
        # 1. 게임 시작
        stage_ctrl = StageController()
        stage_ctrl.start_game()
        
        # 테스트를 위해 돈과 덱 조작 (강력한 시작)
        stage_ctrl.player.gold = 200
        # 화상 카드(c004), 독 카드(c013) 추가
        if stage_ctrl.deck_manager:
            stage_ctrl.deck_manager.append_cards(["c004", "c013"])
            print("[Cheat] 테스트용 특수 카드(화상, 독) 지급 완료")

        # =================================================================
        # [Round 1] 전투: 독/화상 상태이상 테스트
        # =================================================================
        print_separator("⚔️ [Round 1] 전투: 상태이상(독/화상) 테스트")
        
        round_info = stage_ctrl.get_current_round_info()
        battle_ctrl = BattleController()
        battle_ctrl.start_new_battle(stage_ctrl.player, [round_info['monster_info']], stage_ctrl.deck_manager)
        
        # 1-1. 특수 카드 찾아서 쓰기
        print(">> 플레이어 턴")
        hand_cards = battle_ctrl.get_hand_cards_info()
        
        poison_idx = -1
        burn_idx = -1
        
        for i, card in enumerate(hand_cards):
            if "독" in card['name'] or card['name'] == "독기품은 공부":
                poison_idx = i
            elif "화상" in card['name'] or card['name'] == "뜨거운 감자" or "불" in card['description']:
                burn_idx = i
        
        # 없으면 강제로 덱에서 가져와서 손패 첫번째랑 교체 (테스트니까!)
        # (BattleController에는 이런 기능이 없으므로 DeckManager 직접 조작)
        if poison_idx == -1:
            # 독 카드 인스턴스 찾기
            for inst_id in stage_ctrl.deck_manager.master_deck_ids:
                if stage_ctrl.deck_manager.card_instances[inst_id]['card_id'] == "c013":
                    stage_ctrl.deck_manager.hand[0] = inst_id # 교체
                    poison_idx = 0
                    print("   [Cheat] 독 카드 강제 드로우")
                    break
        
        if poison_idx != -1:
            battle_ctrl.on_card_click(poison_idx)
            print(f"   -> 독 카드 사용 로그: {battle_ctrl.get_recent_logs(1)}")
        
        # 1-2. 턴 종료 및 도트딜 확인
        print("\n>> 턴 종료 (도트딜 확인)")
        m_info_before = battle_ctrl.get_monsters_info()[0]
        battle_ctrl.on_end_turn_click()
        m_info_after = battle_ctrl.get_monsters_info()[0]
        
        print(f"   -> 몬스터 HP: {m_info_before['hp']} -> {m_info_after['hp']}")
        if m_info_after['hp'] < m_info_before['hp']:
            print("      ✅ 도트 데미지(또는 몬스터 반격 전 효과)가 적용되었습니다.")
        
        # 전투 승리 처리
        stage_ctrl.finish_battle(is_win=True)


        # =================================================================
        # [Round 2] 전투: 그냥 스킵
        # =================================================================
        print_separator("⚔️ [Round 2] 전투 스킵")
        # 스테이지 진행을 위해 가상의 전투 승리 처리
        stage_ctrl.finish_battle(is_win=True)


        # =================================================================
        # [Round 3] 상점: 카드 제거 & 강화
        # =================================================================
        print_separator("🛒 [Round 3] 상점 이용")
        
        # 1. 카드 제거 (압축)
        print(f"   현재 골드: {stage_ctrl.player.gold}")
        deck_list = stage_ctrl.get_deck_list()
        remove_target = deck_list[0] # 첫 번째 카드 제거
        
        print(f"   -> 카드 제거 시도: {remove_target['name']}")
        msg = stage_ctrl.remove_card(remove_target['instance_id'])
        print(f"      결과: {msg}")
        
        # 2. 카드 강화
        deck_list = stage_ctrl.get_deck_list() # 갱신된 리스트
        upgrade_target = deck_list[0] # (제거되고 남은) 첫 번째 카드
        
        print(f"   -> 카드 강화 시도: {upgrade_target['name']} (Level {upgrade_target['upgrade_level']})")
        msg = stage_ctrl.upgrade_card(upgrade_target['instance_id'])
        print(f"      결과: {msg}")
        
        # 검증
        deck_list_after = stage_ctrl.get_deck_list()
        upgraded_card = deck_list_after[0]
        if upgraded_card['upgrade_level'] > upgrade_target['upgrade_level']:
            print("      ✅ 강화 성공 확인!")
            
        stage_ctrl.stage_manager.finish_round() # 상점 나가기


        # =================================================================
        # [Round 4] 룰렛 (이벤트)
        # =================================================================
        print_separator("🎰 [Round 4] 룰렛 이벤트")
        
        # StageController에는 룰렛 전용 메서드가 없고 stage_manager.play_rest_roulette()을 써야 함
        # 보통 UI에서는 버튼 누르면 이 메서드를 호출함.
        # 여기서는 stage_manager에 직접 접근해서 호출 (컨트롤러에 래퍼 함수 추가 건의 가능)
        
        result = stage_ctrl.stage_manager.play_rest_roulette()
        print(f"   -> 룰렛 결과: {result['kind']} (값: {result['value']})")
        
        if result['kind'] == 'gold':
            print(f"      현재 골드: {stage_ctrl.player.gold}")
        elif result['kind'] == 'heal_hp':
            print(f"      현재 체력: {stage_ctrl.player.hp}")
            
        stage_ctrl.stage_manager.finish_round()


        # =================================================================
        # [Round 5] 중간 보스 (강화된 카드로 승부)
        # =================================================================
        print_separator("👿 [Round 5] 중간 보스전")
        
        round_info = stage_ctrl.get_current_round_info()
        print(f"   상대: {round_info['monster_info'].name} (HP {round_info['monster_info'].hp})")
        
        battle_ctrl = BattleController()
        battle_ctrl.start_new_battle(stage_ctrl.player, [round_info['monster_info']], stage_ctrl.deck_manager)
        
        # 강화된 카드 찾기
        hand_cards = battle_ctrl.get_hand_cards_info()
        upgraded_found = False
        
        print("   [손패 목록]")
        for card in hand_cards:
            # 강화된 카드인지 이름과 파워로 추정
            print(f"    - {card['name']} (공격력 {card['power']})")
            if card['name'] == upgraded_card['name'] and card['power'] > 5: # 기본공격력 5 가정
                upgraded_found = True
        
        if upgraded_found:
            print("      ✅ 강화된 카드가 손패에 등장했습니다! (데미지 증가 확인)")
        
        # 전투 승리 처리
        stage_ctrl.finish_battle(is_win=True)
        
        
        # =================================================================
        # [최종 확인] 데이터 유지
        # =================================================================
        print_separator("📋 최종 상태 점검")
        p_stat = stage_ctrl.get_player_status()
        print(f"   최종 HP: {p_stat['hp']}")
        print(f"   최종 Gold: {p_stat['gold']}")
        print(f"   최종 유물: {p_stat['relics']}")
        
        print("\n🏆 컨트롤러 완전 통합 테스트 완료!")

    # 실행
    run_full_scenario()

except ImportError as e:
    print("\n!!! [치명적 오류] 모듈 Import 실패.")
    print(e)
except Exception as e:
    print(f"\n!!! [테스트 실패] {e}")
    traceback.print_exc()
