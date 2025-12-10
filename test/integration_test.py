# test/integration_test.py

import sys
import os
import traceback
import random

current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(current_dir)
sys.path.append(root_dir)

print(f"--- [TEST] 프로젝트 루트: {root_dir} ---")

try:
    from battle.service import battle_service
    from battle.model.player_model import Player
    from stage.model.stage_player_model import StagePlayer
    from stage.service.stage_service import StageMonsterInfo
    from card.model.Deck_Template import DeckManager
    from card.data.Card_Loading import CardManager
    from card.service.Card_Service import CardService

    print("--- [TEST] 모듈 Import 성공 ---")

    def print_separator(title):
        print(f"\n{'='*40}\n {title}\n{'='*40}")

    def run_ultimate_test():
        print_separator("🚀 [ULTIMATE] 통합 정밀 테스트 시작")
        
        # 1. 플레이어 초기화
        stage_player = StagePlayer(attack_power=0, base_max_mp=3)
        stage_player.hp = 100
        stage_player.max_hp = 100
        stage_player.gold = 100 # 테스트를 위해 초기 자금 넉넉히
        # 덱을 10장으로 설정 (순환 테스트용)
        stage_player.deck = ["c001"] * 5 + ["c004"] * 3 + ["c003"] * 2 # 공격, 화상, 방어
        
        print(f"플레이어 생성: HP 100, MP 3, 덱 10장")

        # =================================================================
        # [스테이지 1] 덱 순환 & 마나 테스트 (장기전)
        # =================================================================
        print_separator("⚔️ [스테이지 1] 덱 순환 & 마나 테스트 (장기전)")
        
        monster_1 = StageMonsterInfo(1, "m001", hp=200, attack_power=5, block=0, name="샌드백", type="normal")
        p_bt, m_bt, d_mgr, c_svc, _ = battle_service.start_battle(stage_player, [monster_1])
        
        # 1턴부터 3턴까지 진행하며 덱이 섞이는지 확인
        used_card_ids = set()
        
        for turn in range(1, 4):
            print(f"\n>> [Turn {turn}]")
            print(f"   손패: {d_mgr.hand} (ID)")
            
            # 손패 기록
            for cid in d_mgr.hand: used_card_ids.add(cid)
            
            # 카드 1장 사용 (마나 있으면)
            if p_bt.mp >= 1:
                card_to_use = d_mgr.hand[0]
                battle_service.play_card(p_bt, m_bt, d_mgr, c_svc, card_to_use, 0)
            
            # 턴 종료
            battle_service.end_player_turn(p_bt, m_bt, d_mgr)
            
            # 마나 회복 확인 (최대 마나 감소 적용)
            expected_mp = 3 if turn == 1 else 2 # 1턴 종료 후 2로 감소
            # (주의: Player.new_turn은 max_mp를 1 감소시키므로, 2턴 시작 시 mp는 2가 됨)
            if turn == 2:
                print(f"   현재 MP: {p_bt.mp}/{p_bt.max_mp} (예상: 2/2)")
                assert p_bt.max_mp == 2, "턴이 지날수록 최대 마나가 감소해야 합니다."

        # 3턴 종료 시점: 총 15장을 뽑았으므로(5+5+5), 10장 덱이 한 바퀴 돌았어야 함.
        print(f"\n>> 덱 순환 확인: 3턴 동안 만난 고유 카드 ID 개수: {len(used_card_ids)}")
        assert len(used_card_ids) == 10, "덱의 모든 카드가 한 번씩은 손패에 들어왔어야 합니다."
        print("✅ 덱 순환 정상!")
        
        # 전투 강제 종료 (승리 처리)
        stage_player.hp = p_bt.hp
        stage_player.gold += 50


        # =================================================================
        # [스테이지 2] 상태 이상 (화상) 정밀 테스트
        # =================================================================
        print_separator("🔥 [스테이지 2] 상태 이상(화상) 지속시간 테스트")
        
        # 화상 카드(c004: 화상 공격)를 덱에 가지고 있음
        monster_2 = StageMonsterInfo(2, "m001", hp=100, attack_power=5, block=0, name="실험체", type="normal")
        p_bt, m_bt, d_mgr, c_svc, _ = battle_service.start_battle(stage_player, [monster_2])
        
        # 강제로 화상 카드(c004)를 손패에 쥐어줌 (테스트용)
        burn_card_instance = d_mgr._create_new_card_instance("c004")
        d_mgr.hand.insert(0, burn_card_instance)
        
        # 화상 카드 사용
        print(">> 화상 카드 사용!")
        battle_service.play_card(p_bt, m_bt, d_mgr, c_svc, burn_card_instance, 0)
        
        monster = m_bt[0]
        # c004는 'fire' 속성 -> CardService에서 화상(3턴) 적용한다고 가정 (CardService 로직 확인 필요)
        # CardService.py의 _apply_generic_attack을 보면 fire는 3턴 적용함.
        
        print(f"   몬스터 상태이상: {monster.status_effects}")
        assert 'fire' in monster.status_effects, "화상 상태이상이 걸려야 합니다."
        initial_duration = monster.status_effects['fire']['duration']
        print(f"   화상 지속시간: {initial_duration}턴")
        
        # 턴 종료 반복하며 데미지와 지속시간 확인
        prev_hp = monster.hp
        for i in range(initial_duration):
            print(f"\n>> 턴 종료 {i+1}회차")
            battle_service.end_player_turn(p_bt, m_bt, d_mgr)
            
            # 체력 감소 확인
            print(f"   HP: {prev_hp} -> {monster.hp}")
            assert monster.hp < prev_hp, "화상 데미지로 체력이 감소해야 합니다."
            prev_hp = monster.hp
            
            # 지속시간 감소 확인
            if i < initial_duration - 1:
                current_dur = monster.status_effects['fire']['duration']
                print(f"   남은 지속시간: {current_dur}")
                assert current_dur == initial_duration - (i + 1), "지속시간이 1씩 줄어야 합니다."
        
        # 효과 종료 확인
        print("\n>> 효과 종료 확인")
        assert 'fire' not in monster.status_effects, "지속시간이 끝나면 상태이상이 사라져야 합니다."
        print("✅ 상태 이상(화상) 라이프사이클 정상!")
        
        stage_player.hp = p_bt.hp


        # =================================================================
        # [스테이지 3] 상점 & 강화 효과 검증
        # =================================================================
        print_separator("🛒 [스테이지 3] 상점: 카드 강화")
        
        # 덱에서 'c001'(공격) 카드 하나를 찾아 강화
        target_instance_id = d_mgr.master_deck_ids[0]
        
        # 강화 전 데미지 계산
        base_card, data_before = c_svc.get_card_details(target_instance_id)
        dmg_before = int(base_card.power * data_before['modifier'])
        print(f"강화 전 데미지: {dmg_before}")
        
        # 강화 (DeckManager 기능)
        d_mgr.upgrade_card(target_instance_id)
        
        # 강화 후 데이터 확인
        _, data_after = c_svc.get_card_details(target_instance_id)
        dmg_after = int(base_card.power * data_after['modifier'])
        print(f"강화 후 데미지: {dmg_after} (배율: {data_after['modifier']})")
        
        assert dmg_after > dmg_before, "강화 후 데미지가 올라야 합니다."
        print("✅ 강화 데이터 적용 확인!")


        # =================================================================
        # [스테이지 4] 강화된 카드로 실전 전투
        # =================================================================
        print_separator("⚔️ [스테이지 4] 강화된 카드로 전투")
        
        monster_3 = StageMonsterInfo(4, "m001", hp=50, attack_power=5, block=0, name="테스트몹", type="normal")
        p_bt, m_bt, d_mgr, c_svc, _ = battle_service.start_battle(stage_player, [monster_3])
        
        # 강화된 카드가 손패에 들어올 때까지 드로우 (테스트니까 강제로 찾음)
        if target_instance_id in d_mgr.hand:
            print("   -> 첫 손패에 강화된 카드 잡힘!")
        else:
            print("   -> 손패에 없어서 강제로 가져옴 (테스트)")
            d_mgr.hand[0] = target_instance_id # 바꿔치기
            
        # 사용
        battle_service.play_card(p_bt, m_bt, d_mgr, c_svc, target_instance_id, 0)
        
        # 몬스터 체력이 강화된 데미지만큼 빠졌는지 확인
        expected_hp = 50 - dmg_after
        print(f"   몬스터 HP: {m_bt[0].hp} (예상: {expected_hp})")
        assert m_bt[0].hp == expected_hp, "강화된 데미지가 실전에 적용되어야 합니다."
        print("✅ 실전 데미지 적용 확인!")
        
        stage_player.hp = p_bt.hp


        # =================================================================
        # [스테이지 5] 보스전 (유물 효과 & 총력전)
        # =================================================================
        print_separator("👹 [스테이지 5] 보스전 & 유물")
        
        # 유물 추가 (마나 +2)
        stage_player.add_relic("exam_archive")
        
        boss = StageMonsterInfo(5, "m002", hp=300, attack_power=10, block=10, name="보스", type="mid_boss")
        p_bt, m_bt, d_mgr, c_svc, _ = battle_service.start_battle(stage_player, [boss])
        
        print(f"   시작 마나: {p_bt.max_mp} (기본3 + 유물2 = 5 예상)")
        assert p_bt.max_mp == 5, "유물 효과로 마나가 5여야 합니다."
        
        # 1턴: 전력 공격
        print(">> 1턴: 전력 공격")
        attacks = 0
        for cid in list(d_mgr.hand):
            if p_bt.mp >= 1:
                battle_service.play_card(p_bt, m_bt, d_mgr, c_svc, cid, 0)
                attacks += 1
        print(f"   -> 카드 {attacks}장 사용")
        
        battle_service.end_player_turn(p_bt, m_bt, d_mgr)
        print(f"   -> 보스 반격 후 HP: {p_bt.hp}")
        
        print("\n🏆 모든 정밀 통합 테스트 완료!")

    # 실행
    run_ultimate_test()

except ImportError as e:
    print("\n!!! [치명적 오류] 모듈 Import 실패. 경로를 확인하세요.")
    print(e)
except Exception as e:
    print(f"\n!!! [테스트 실패] {e}")
    traceback.print_exc()
