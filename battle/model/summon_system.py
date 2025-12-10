import random
from typing import List, Dict, Any, TYPE_CHECKING

# 순환 참조 방지 (타입 힌트만 사용하고 실제 임포트는 하지 않음)
if TYPE_CHECKING:
    from battle.model.player_model import Player
    from battle.model.monster_model import Monster
    from card.model.Deck_Template import DeckManager

# ====================================================================
# [1] 아군 보조 캐릭터 정의 (SUMMON_CHRS)
# ====================================================================
SUMMON_CHRS = {
    "STUDENT_A": { # 공격형 소환수: 무작위 적에게 공격
        "name": "학우 A (공격)",
        "action_type": "attack",
        "power": 10, 
    },
    "STUDENT_B": { # 지원형 소환수: 플레이어 버프 + 무작위 적 디버프
        "name": "학우 B (지원)",
        "action_type": "support",
        "buff_key": "strength",
        "buff_value": 1, 
        "debuff_key": "vulnerable",
        "debuff_value": 5 
    },
    "STUDENT_C": { # 방어형 소환수: 방어도 증가 + 드로우
        "name": "학우 C (방어)",
        "action_type": "defence",
        "defence_power": 5,
        "draw_amount": 1
    }
}


# ====================================================================
# [2] 아군 보조 캐릭터 행동 실행 함수
# ====================================================================
def execute_summon_action(player: 'Player', active_monsters: List['Monster'],deck_manager: 'DeckManager', selected_summon_key: str) -> List[str]:
    """
    선택된 아군 보조 캐릭터 하나의 턴을 실행하고 로그를 반환합니다.
    (이 함수가 BattleService에서 호출됩니다.)
    """
    logs = []
    
    summon_def = SUMMON_CHRS.get(selected_summon_key)
    if not summon_def:
        return [f"경고: 선택된 캐릭터 키 '{selected_summon_key}' 정의를 찾을 수 없습니다."]

    # 1. 몬스터 부재 시 행동 불가
    if not active_monsters:
        logs.append(f"🤷‍♀️ {summon_def['name']}: 공격/디버프할 적이 없어 턴을 쉽니다.")
        return logs
        
    # 2. 무작위 타겟 선정
    target_monster = random.choice(active_monsters) 
    
    # 3. 행동 타입에 따른 로직 분기
    if summon_def['action_type'] == "attack":
        # 공격형 소환수 로직
        damage = summon_def['power']
        # ⚠️ 실제 환경에서는 player.take_damage 대신 monster.take_damage를 사용해야 함
        target_monster.take_damage(damage) 
        logs.append(f"👊 {summon_def['name']}이(가) {target_monster.name}에게 {damage} 피해를 입혔습니다.")
        
    elif summon_def['action_type'] == "support":
        # 지원형 소환수 로직
        
        # 플레이어 버프
        player.apply_buff(summon_def['buff_key'], summon_def['buff_value'])
        logs.append(f"🌟 {summon_def['name']}이(가) 플레이어에게 {summon_def['buff_key']} 버프를 부여했습니다.")
        
        # 무작위 적에게 디버프
        target_monster.apply_buff(summon_def['debuff_key'], summon_def['debuff_value'])
        logs.append(f"⬇️ {summon_def['name']}이(가) {target_monster.name}에게 {summon_def['debuff_key']} 디버프를 걸었습니다.")
        
    elif summon_def['action_type'] == "defence":
        # 공격형 소환수 로직
        block = summon_def['defence_power']
        draw = summon_def['draw_amount']
        player.gain_block(block)
        deck_manager.draw_card(draw)
        # ⚠️ 실제 환경에서는 player.take_damage 대신 monster.take_damage를 사용해야 함
        logs.append(f"👊 {summon_def['name']}이(가) 플레이어에게 {block}만큼의 방어도를 부여하고 카드를 {draw}장 뽑았습니다.")

    return logs