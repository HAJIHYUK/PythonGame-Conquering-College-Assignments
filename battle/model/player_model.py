# battle/model/player_model.py

class Player:
    """
    전투 중인 플레이어의 상태를 관리하는 객체입니다.

    [주요 시스템 설명]

    1. 공격력 (attack_power) 시스템:
       - 모든 공격 데미지는 `player.attack_power + card.value` 공식으로 계산됩니다.
       - `attack_power`는 '힘(strength)' 버프를 통해서만 증가하는 영구적인 스탯입니다.

    2. 마나 (MP) 시스템:
       - 매 턴이 시작될 때마다 최대 마나(`max_mp`)가 1씩 영구적으로 감소합니다.
       - 현재 마나(`mp`)는 감소된 `max_mp` 값으로 완전히 회복됩니다.
       - 이를 통해 전투가 길어질수록 플레이어가 한 턴에 할 수 있는 행동이 제약됩니다.

    3. 방어력 (block) 및 취약 (vulnerable):
       - `block`은 음수가 될 수 있으며, 이 경우 공격을 받을 때 추가 피해를 받습니다.
       - '취약'은 대상의 `block`을 즉시 감소시키는 효과입니다.

    Attributes:
        max_hp (int): 최대 체력
        hp (int): 현재 체력
        max_mp (int): 현재의 최대 마나 (매 턴 감소)
        mp (int): 현재 마나
        block (int): 현재 방어도
        attack_power (int): 기본 공격력 ('힘'으로 증가)
        buffs (dict): '힘', '취약'을 제외한 나머지 기간제 버프/디버프 목록
    """
    def __init__(self, max_hp: int, max_mp: int):
        """
        Player 객체를 초기화합니다.
        전투 시작 시의 최대 체력과 최대 마나를 설정합니다.
        """
        self.max_hp = max_hp
        self.hp = max_hp
        self.max_mp = max_mp
        self.mp = max_mp
        self.block = 0
        self.attack_power = 0
        self.buffs = {}

    def take_damage(self, amount: int):
        """
        플레이어가 피해를 입는 로직입니다.
        피해량 = 기본 피해량 - 방어력 (방어력이 음수면 피해량 증가)
        """
        final_damage = amount - self.block
        self.block = max(0, self.block - amount)
        if final_damage > 0:
            self.hp -= final_damage

    def gain_block(self, amount: int):
        """방어도를 얻습니다."""
        self.block += amount

    def heal(self, amount: int):
        """
        체력을 회복합니다. 최대 체력을 초과할 수 없습니다.
        """
        old_hp = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        healed_amount = self.hp - old_hp
        print(f"플레이어가 {healed_amount}만큼 회복했습니다! (현재 HP: {self.hp})")

    def apply_buff(self, buff_type: str, value: int):
        """
        버프/디버프를 적용합니다.
        - 'strength': `attack_power`를 직접 증가시키는 영구 버프입니다.
        - 'vulnerable': `block`을 직접 감소시키는 즉발성 디버프입니다.
        - 그 외: `buffs` 딕셔너리에 기간제 버프로 저장됩니다.
        """
        if buff_type == 'strength':
            self.attack_power += value
            print(f"플레이어의 공격력이 {value}만큼 증가했습니다! (현재 공격력: {self.attack_power})")
        elif buff_type == 'vulnerable':
            self.block -= value
            print(f"플레이어의 방어력이 {value}만큼 감소했습니다! (현재 방어력: {self.block})")
        else:
            current_value = self.buffs.get(buff_type, 0)
            self.buffs[buff_type] = current_value + value
            print(f"플레이어에게 {buff_type}({value}) 효과 적용! (현재 총: {self.buffs[buff_type]})")

    def process_turn_end_buffs(self):
        """
        턴 종료 시, 지속 시간이 있는 디버프들의 턴 수를 감소시킵니다.
        'strength', 'vulnerable' 같은 버프는 이 로직의 영향을 받지 않습니다.
        """
        temporary_buffs = ['frail'] # 예시: '약화' 같은 기간제 디버프
        for buff_type in temporary_buffs:
            if buff_type in self.buffs:
                self.buffs[buff_type] -= 1
                if self.buffs[buff_type] <= 0:
                    del self.buffs[buff_type]
                    print(f"플레이어의 {buff_type} 효과가 사라졌습니다.")

    def is_dead(self) -> bool:
        """플레이어의 생존 여부를 확인합니다."""
        return self.hp <= 0

    def new_turn(self):
        """
        새로운 턴이 시작될 때 플레이어의 상태를 초기화/업데이트합니다.
        """
        # 1. 매 턴 최대 마나 1 감소 (최소 0)
        self.max_mp = max(0, self.max_mp - 1)
        # 2. 현재 마나를 감소된 최대치만큼 회복
        self.mp = self.max_mp
        # 3. 방어도는 0으로 초기화
        self.block = 0

    def __str__(self):
        """플레이어의 현재 상태를 문자열로 표현합니다."""
        buff_str = ""
        if self.buffs:
            buff_items = [f"{key}:{value}" for key, value in self.buffs.items()]
            buff_str = " | " + ", ".join(buff_items)
        return f"플레이어 | HP: {self.hp}/{self.max_hp} | AP: {self.attack_power} | 방어도: {self.block} | MP: {self.mp}/{self.max_mp}{buff_str}"
