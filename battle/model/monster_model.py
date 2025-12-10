# battle/model/monster_model.py

import random

class Monster:
    """
    전투 중인 몬스터의 상태를 관리하는 객체입니다.

    [주요 시스템 설명]

    1. 공격력 (attack_power) 시스템:
       - 몬스터의 공격 데미지는 `monster.attack_power + action['value']` 공식으로 계산됩니다.
       - `attack_power`는 몬스터가 스스로 거는 '힘(strength)' 버프를 통해서만 증가합니다.
       - `action['value']`는 `monsters.json`에 정의된 각 행동의 고유 피해량입니다.

    2. 행동 (Action) 시스템:
       - 몬스터는 단일 공격력 값을 갖지 않고, `actions` 리스트에 정의된 여러 행동 중
         하나를 매 턴 랜덤하게 선택하여 수행합니다. 이를 통해 다양한 패턴을 만듭니다.

    3. 방어력 (block) 및 취약 (vulnerable):
       - `block`은 음수가 될 수 있으며, 이 경우 공격을 받을 때 추가 피해를 받습니다.
       - '취약'은 대상의 `block`을 즉시 감소시키는 효과입니다.

    Attributes:
        id, name, max_hp, hp, actions, current_action
        attack_power (int): 기본 공격력 ('힘'으로 증가)
        block (int): 현재 방어도
        status_effects (dict): 중독, 화상 등 기간제 데미지 효과
        buffs (dict): '힘', '취약'을 제외한 나머지 버프/디버프 목록
    """
    def __init__(self, monster_id: str, name: str, max_hp: int, actions: list):
        """
        Monster 객체를 초기화합니다.
        monsters.json의 데이터를 바탕으로 생성됩니다.
        """
        self.id = monster_id
        self.name = name
        self.max_hp = max_hp
        self.hp = max_hp
        self.actions = actions
        self.current_action = None
        self.status_effects = {} # 딕셔너리로 복구 (현실적인 타협안)
        self.attack_power = 0
        self.buffs = {}
        self.block = 0

    def take_damage(self, amount: int):
        """
        몬스터가 피해를 입는 로직입니다.
        피해량 = 기본 피해량 - 방어력 (방어력이 음수면 피해량 증가)
        """
        final_damage = amount - self.block
        self.block = max(0, self.block - amount)
        if final_damage > 0:
            self.hp -= final_damage

    def gain_block(self, amount: int):
        """방어도를 얻습니다."""
        self.block += amount

    def apply_status(self, effect_type: str, damage: int, duration: int):
        """상태 이상 효과(중독, 화상 등)를 적용합니다. (중복 시 턴 연장)"""
        if effect_type in self.status_effects:
            # 데미지는 더 강한 쪽을 따라감 (또는 합산하지 않음)
            current = self.status_effects[effect_type]
            current['damage'] = max(current['damage'], damage)
            current['duration'] += duration # 턴 수는 합산 (연장)
        else:
            self.status_effects[effect_type] = {'damage': damage, 'duration': duration}
        print(f"{self.name}에게 {effect_type} 효과 적용! (데미지: {self.status_effects[effect_type]['damage']}, 남은턴: {self.status_effects[effect_type]['duration']})")

    def apply_buff(self, buff_type: str, value: int):
        """
        버프/디버프를 적용합니다.
        - 'strength': `attack_power`를 직접 증가시키는 영구 버프입니다.
        - 'vulnerable': `block`을 직접 감소시키는 즉발성 디버프입니다.
        - 그 외: `buffs` 딕셔너리에 기간제 버프로 저장됩니다.
        """
        if buff_type == 'strength':
            self.attack_power += value
            print(f"{self.name}의 공격력이 {value}만큼 증가했습니다! (현재 공격력: {self.attack_power})")
        elif buff_type == 'vulnerable':
            self.block -= value
            print(f"{self.name}의 방어력이 {value}만큼 감소했습니다! (현재 방어력: {self.block})")
        else:
            current_value = self.buffs.get(buff_type, 0)
            self.buffs[buff_type] = current_value + value
            print(f"{self.name}에게 {buff_type}({value}) 효과 적용! (현재 총: {self.buffs[buff_type]})")

    def process_end_of_turn_effects(self):
        """턴 종료 시, 상태 이상 데미지를 처리하고 기간제 버프의 턴을 감소시킵니다."""
        # 1. 상태 이상(중독, 화상) 데미지 처리
        for effect_type in list(self.status_effects.keys()):
            effect = self.status_effects[effect_type]
            damage = effect['damage']
            
            print(f"{self.name}이(가) {effect_type} 효과로 {damage}의 피해를 입었습니다!")
            self.take_damage(damage)
            
            effect['duration'] -= 1
            if effect['duration'] <= 0:
                del self.status_effects[effect_type]
                print(f"{self.name}의 {effect_type} 효과가 사라졌습니다.")
        
        # 2. 그 외 기간제 버프/디버프 처리
        temporary_buffs = ['frail'] # 예시: '약화' 같은 기간제 디버프
        for buff_type in temporary_buffs:
            if buff_type in self.buffs:
                self.buffs[buff_type] -= 1
                if self.buffs[buff_type] <= 0:
                    del self.buffs[buff_type]
                    print(f"{self.name}의 {buff_type} 효과가 사라졌습니다.")

    def new_turn(self):
        """새로운 턴이 시작될 때 몬스터의 상태를 초기화합니다."""
        self.block = 0

    def is_dead(self) -> bool:
        """몬스터의 생존 여부를 확인합니다."""
        return self.hp <= 0

    def decide_next_action(self):
        """actions 리스트에서 다음 행동을 무작위로 결정합니다."""
        if self.actions:
            self.current_action = random.choice(self.actions)

    @classmethod
    def from_json_data(cls, data: dict):
        """JSON 데이터로부터 Monster 객체를 생성합니다."""
        monster = cls(
            monster_id=data['id'],
            name=data['name'],
            max_hp=data['hp'],
            actions=data['actions']
        )
        # monsters.json에 기본 공격력이 정의되어 있다면 여기서 설정
        if 'attack_power' in data:
            monster.attack_power = data['attack_power']
        return monster

    def __str__(self):
        """몬스터의 현재 상태를 문자열로 표현합니다."""
        intent_str = "..."
        if self.current_action:
            action_type = self.current_action.get('type', '알 수 없음')
            action_value = self.current_action.get('value', '')
            intent_str = f"{action_type} {action_value}"

        status_str = ""
        if self.status_effects:
            status_items = [f"{e['type']}({e['damage']}/{e['duration']}턴)" for e in self.status_effects]
            status_str = " | " + ", ".join(status_items)
            
        buff_str = ""
        if self.buffs:
            buff_items = [f"{key}:{value}" for key, value in self.buffs.items()]
            buff_str = " | " + ", ".join(buff_items)

        return f"몬스터: {self.name} | HP: {self.hp}/{self.max_hp} | AP: {self.attack_power} | 방어도: {self.block} | 행동 예고: {intent_str}{status_str}{buff_str}"
