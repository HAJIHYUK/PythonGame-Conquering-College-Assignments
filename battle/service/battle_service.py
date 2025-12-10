# battle/service/battle_service.py

import json
import os
import pygame
from battle.model.player_model import Player
from battle.model.monster_model import Monster
from battle.model import summon_system

# --- 다른 팀 모듈 import ---
try:
    from card.model.Card_Template import NewCard
    from card.model.Deck_Template import DeckManager
    from card.data.Card_Loading import CardManager
    from card.service.Card_Service import CardService
    from stage.model.stage_player_model import StagePlayer
    from stage.service.stage_service import StageMonsterInfo
except ImportError as e:
    print(f"Error importing modules: {e}")
    pass


# --- 전투 결과 및 상태 데이터 ---
class BattleResult:
    def __init__(self, status: str, message: str = ""):
        self.status = status
        self.message = message


# --- 상수 ---
BATTLE_CONTINUE = "BATTLE_CONTINUE"
BATTLE_WIN = "BATTLE_WIN"
BATTLE_LOSE = "BATTLE_LOSE"



# ================================
#       소리 재생 함수
# ================================
def play_attack_sound():
    """
    공격 카드 사용 시 jab.mp3 소리를 재생합니다.
    """
    try:
        # assets/sounds 폴더 경로
        sound_path = os.path.join(
            os.path.dirname(__file__),  # battle/service
            '../../ui/assets/sounds/jab.mp3'  # ui/assets/sounds/jab.mp3로 이동
        )
        
        if os.path.exists(sound_path):
            # pygame이 초기화되어 있다면 소리 재생
            if pygame.mixer.get_init():
                sound = pygame.mixer.Sound(sound_path)
                sound.play()
        else:
            print(f"경고: 소리 파일을 찾을 수 없습니다: {sound_path}")
    except Exception as e:
        print(f"소리 재생 중 오류 발생: {e}")


# ================================
#       전투 시작
# ================================
def start_battle(stage_player: StagePlayer, monster_infos: list[StageMonsterInfo],
                 external_deck_manager: DeckManager = None, selected_summon_key: str = "STUDENT_A"):

    logs = []

    # --------------------------
    # 1. Player 생성
    # --------------------------
    max_mp = getattr(stage_player, 'base_max_mp', 10)
    if hasattr(stage_player, 'get_effective_max_mp'):
        max_mp = stage_player.get_effective_max_mp()

    player = Player(max_hp=getattr(stage_player, 'max_hp', 100), max_mp=max_mp)
    player.hp = getattr(stage_player, 'hp', player.max_hp)
    player.attack_power = getattr(stage_player, 'attack_power', 0)

    # --------------------------
    # 2. Monster 생성
    # --------------------------
    monsters = []
    for info in monster_infos:
        actions = getattr(info, 'actions', [])
        if not actions:
            actions = [{"type": "attack", "value": 0}]

        m = Monster(
            monster_id=info.monster_id,
            name=info.name,
            max_hp=info.hp,
            actions=actions
        )

        m.hp = info.hp
        m.attack_power = getattr(info, 'attack_power', 0)
        m.block = getattr(info, 'block', 0)

        monsters.append(m)

    for m in monsters:
        m.decide_next_action()

    # --------------------------
    # 3. DeckManager 설정
    # --------------------------
    card_manager = CardManager() if 'CardManager' in globals() else None

    if external_deck_manager:
        deck_manager = external_deck_manager
        logs.append("기존 덱 매니저를 불러왔습니다.")
    else:
        deck_manager = DeckManager(card_manager=card_manager)
        if hasattr(stage_player, 'deck') and stage_player.deck:
            deck_manager.append_cards(stage_player.deck)
            logs.append(f"플레이어 덱 {len(stage_player.deck)}장을 불러왔습니다.")
        else:
            logs.append("플레이어 덱 정보 없음 → 기본 덱 사용")

    # --------------------------
    # 4. CardService 생성
    # --------------------------
    if 'CardService' in globals():
        card_service = CardService(
            card_manager=card_manager,
            deck_manager=deck_manager,
            stageplayer=stage_player
        )
    else:
        class MockCardService:
            def use_card(self, instance_id, player, target):
                return "Test Mode: Mock Card Used"
        card_service = MockCardService()

    # 전투 시작 초기화
    deck_manager.start_battle()
    drawn_cards = deck_manager.draw_card(5)

    logs.append(f"전투 시작! (몬스터: {len(monsters)}마리)")

    # 손패 로그
    hand_names = []
    for item in drawn_cards:
        if isinstance(item, tuple):
            for elem in item:
                if hasattr(elem, "name") and not isinstance(elem, dict):
                    hand_names.append(elem.name)
                    break

    logs.append(f"손패: {hand_names}")

    return player, monsters, deck_manager, card_service, logs



# ================================
#      카드 사용
# ================================
def play_card(player: Player, monsters: list[Monster],
              deck_manager: DeckManager, card_service: CardService,
              instance_id: int, target_monster_index: int | None):

    logs = []

    # --- 카드 정보 가져오기 ---
    details = card_service.get_card_details(instance_id)
    if not details:
        logs.append("오류: 카드 정보를 찾을 수 없습니다.")
        return logs

    base_card, _ = details

    target = None
    target_type = getattr(base_card, 'target', 'single_enemy')

    # --------------------------
    # 대상 판정
    # --------------------------
    if target_type in ("single_enemy", "enemy"):
        if target_monster_index is None or not (0 <= target_monster_index < len(monsters)):
            logs.append("오류: 타겟 지정 필요")
            return logs

        target = monsters[target_monster_index]

        if target.is_dead():
            logs.append("오류: 이미 죽은 몬스터입니다.")
            return logs

        logs.append(f"{base_card.name} → {target.name} 공격")

    elif target_type == "all_enemies":
        target = [m for m in monsters if not m.is_dead()]
        logs.append(f"{base_card.name} 전체 공격!")

    else:
        logs.append(f"{base_card.name} 사용")
    

    # --------------------------
    # 실제 카드 효과 적용
    # --------------------------

    result_msg = card_service.use_card(instance_id, player, target)
    if "오류: 마나" in result_msg:
        logs.append("마나가 부족합니다! (카드 사용 불가)")
        return logs
    elif "오류" in result_msg:
        logs.append(result_msg)
        return logs

    # 카드가 성공적으로 사용되었으므로 공격 카드면 소리 재생
    # 공격력이 있는 카드일 때만 사운드 재생
    card_details = card_service.get_card_details(instance_id)
    if card_details:
        base_card, _ = card_details
        # 공격 타입이고 파워가 0보다 크면 공격 사운드 재생
        # power가 리스트일 수 있으므로 체크
        power = base_card.power
        has_power = False
        if isinstance(power, list):
            has_power = any(p > 0 for p in power)
        else:
            has_power = power > 0
        
        if base_card.card_type == "attack" and has_power:
            play_attack_sound()
    
    deck_manager.play_card(instance_id)
    logs.append(result_msg)


    # ================================================
    # 🔥 (중요) 죽음 연출: pending_death 적용
    # ================================================
    # 단일 공격인 경우만 적용
    if isinstance(target, Monster):
        if target.hp <= 0:
            # 죽음 유예 켜기
            target.pending_death = True

    # 전체 공격인 경우
    if isinstance(target, list):
        for t in target:
            if t.hp <= 0:
                t.pending_death = True


    return logs



# ================================
#      턴 종료
# ================================
def end_player_turn(player: Player, monsters: list[Monster], deck_manager: DeckManager, selected_summon_key: str):
    logs = []
    logs.append("플레이어 턴 종료")

    # ⭐️ 1. 아군 보조 캐릭터(소환수) 턴 실행 (추가) ⭐️
    active_monsters = [m for m in monsters if not m.is_dead()]
    logs.extend(summon_system.execute_summon_action(player, active_monsters, deck_manager, selected_summon_key))
    
    # 몬스터 행동 처리
    for m in monsters:
        if not m.is_dead():
            act = m.current_action
            if act:
                t = act.get("type")
                v = act.get("value", 0)

                if t == "attack":
                    dmg = m.attack_power + v
                    logs.append(f"{m.name}이(가) {dmg} 피해를 가했습니다!")
                    player.take_damage(dmg)

                elif t == "defense":            
                    m.gain_block(v)
                    logs.append(f"{m.name} 방어도 +{v}")
                    

                elif t == "buff":
                    m.apply_buff(act["buff_type"], v)
                    logs.append(f"{m.name} 버프 적용")

                elif t == "debuff":
                    player.apply_buff(act["buff_type"], v)
                    logs.append(f"{m.name} 디버프 적용")

            # 턴 종료 효과
            m.process_end_of_turn_effects()
            m.decide_next_action()

    logs.append("몬스터 턴 종료")

    # 플레이어 새 턴 준비
    player.new_turn()
    deck_manager.end_turn_cleanup()
    drawn = deck_manager.draw_card(5)

    logs.append("새로운 턴 시작")

    names = []
    for item in drawn:
        if isinstance(item, tuple):
            for elem in item:
                if hasattr(elem, "name") and not isinstance(elem, dict):
                    names.append(elem.name)
                    break
    logs.append(f"손패: {names}")

    return logs



# ================================
#     전투 종료 판정
# ================================
def check_battle_status(player: Player, monsters: list[Monster]):

    # 플레이어 사망
    if player.is_dead():
        return BattleResult(BATTLE_LOSE, "플레이어 사망")

    # 몬스터가 실제로 모두 죽었는지 확인
    # pending_death=True 인 몬스터는 '아직 안 죽은 것'으로 처리됨
    if all(m.is_dead() for m in monsters):
        return BattleResult(BATTLE_WIN, "모든 적 처치")

    return BattleResult(BATTLE_CONTINUE)


# ================================
#      아이템 사용 로직
# ================================
def use_item(player: Player, inventory: dict, item_key: str):
    """
    아이템을 사용하는 비즈니스 로직입니다.
    """
    if item_key not in inventory:
        return False, "아이템이 없습니다."

    effect_msg = ""
    success = False

    # 아이템 효과 정의
    if item_key == "hp_potion":
        player.heal(20)
        effect_msg = "체력을 20 회복했습니다."
        success = True
    elif item_key == "strength_potion":
        player.apply_buff("strength", 2)
        effect_msg = "힘(공격력)이 2 증가했습니다."
        success = True
    elif item_key == "shield_potion":
        player.gain_block(10)
        effect_msg = "방어도 10을 얻었습니다."
        success = True
    else:
        return False, "알 수 없는 아이템 효과입니다."

    # 사용 성공 시 인벤토리 차감
    if success:
        inventory[item_key] -= 1
        if inventory[item_key] <= 0:
            del inventory[item_key]

    return success, effect_msg
