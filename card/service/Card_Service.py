from __future__ import annotations  # 타입 힌트 순환 참조 방지
# card/service.py
from typing import TYPE_CHECKING
from typing import List, Optional, Union
import random
from stage.model.stage_player_model import StagePlayer
if TYPE_CHECKING:
    # NewCard 클래스는 실제로 임포트해야 합니다. (편의상 같은 파일에 있다면 제외)
    from card.model.Card_Template import NewCard
   
    from card.data.Card_Loading import CardManager 
    # Player/Monster 모델을 임포트합니다.
    from battle.model.player_model import Player
    from battle.model.monster_model import Monster 
    from card.model.Deck_Template import DeckManager


class CardService:
    def __init__(self, card_manager: 'CardManager', deck_manager: 'DeckManager', stageplayer: 'StagePlayer'):
        self.manager = card_manager
        self.deck_manager = deck_manager
        self.stageplayer = stageplayer

    def get_card_details(self, instance_id: int) -> Optional[tuple['NewCard', dict]]:
        """
        인스턴스 ID를 사용하여 기본 카드 객체와 강화 데이터를 함께 반환하는 헬퍼 함수.
        """
        instance_data = self.deck_manager.card_instances.get(instance_id)
        if instance_data:
            base_card = self.manager.get_card_by_id(instance_data['card_id'])
            if base_card:
                return base_card, instance_data
        return None
    
    # card/service.py (수정)

    def use_card(self, instance_id: int, player: 'Player', target: Union['Monster', List['Monster']] = None) -> str:
        """
        특정 인스턴스 ID의 카드를 플레이어가 대상에게 사용하고 효과를 적용합니다.
        """
        card_details = self.get_card_details(instance_id) # ⭐️ 헬퍼 함수 사용
        
        if not card_details:
            return f"오류: 인스턴스 ID {instance_id}에 해당하는 카드를 찾을 수 없습니다."
            
        base_card, instance_data = card_details
        card_name = instance_data.get('name', base_card.name) # 강화된 카드 이름 (있다면)
        
        # ⭐️ 강화 배율을 가져옴
        modifier = instance_data.get('modifier', 1.0) 
        use_cost = base_card.cost - self.stageplayer.card_mp_cost_reduction

        # 1. 마나 확인 및 소비
        if player.mp < use_cost: # 마나 비용은 기본 카드에서 확인
            return f"오류: 마나({player.mp})가 부족합니다. (필요 마나: {use_cost})"
        if not use_cost<0:
            player.mp -= use_cost
        
        # 2. 대상(Target)에 따라 로직 분기 (기존 로직 유지)
        if base_card.target == "enemy" and target is None:
            return "오류: 적 대상 카드이나, 대상 몬스터가 지정되지 않았습니다."
        
        # ⭐️ 모든 하위 함수에 강화 배율(modifier)을 전달
        if base_card.target == "single_enemy":
            result = self._handle_target_enemy_card(base_card, instance_data, player, target, modifier)
        elif base_card.target == "self":
            result = self._handle_self_card(base_card, instance_data, player, modifier, instance_id)
        elif base_card.target == "all_enemies":
            # ⭐️ 대상이 몬스터 리스트인지 확인 ⭐️
            if not isinstance(target, list) or not target:
                return "오류: 전체 적 대상 카드이나, 대상 몬스터 리스트가 지정되지 않았습니다."
            # target이 몬스터 리스트인 경우, targets로 명확히 하여 핸들러에 전달
            result = self._handle_target_all_enemies_card(base_card, instance_data, player, target, modifier)
        else:
            result = f"오류: 알 수 없는 대상 '{base_card.target}' 입니다."
            
        return f"'{card_name}' 사용! {result}"
    
 # card/service.py 내부 (CardService 클래스)

    def _handle_target_enemy_card(self, card: 'NewCard', instance_data: dict, 
                                player: 'Player', target: 'Monster', modifier: float) -> str: # ⭐️ modifier 인자 추가
        """대상이 몬스터(enemy)인 카드의 특화 로직을 처리합니다."""
        
        power = card.power #리스트일수도 아닐수도
        
        # ⭐️ 1. 카드 이름에 따른 특화 로직 (유동성 확보) ⭐️
        if card.name == "지연된 알람":
            # 특화 공격 로직: 기본 공격 + 취약(vulnerable) 디버프 적용
            # 순수 공격량 = 기본 파워 * 강화 배율
            if not isinstance(power, list) or len(power) < 2:
                return "오류: '지연된 알람' 카드는 power 필드가 [피해, 지속시간] 리스트여야 합니다."
                
            pure_power = int(power[0] * modifier)
            target.hp += pure_power*2
            
            target.apply_status(card.attribute,pure_power,power[1])
            return f"체력을 {-pure_power}회복시키고 독을 {pure_power},{power[1]}부여했습니다."
            
        elif card.name == "복습":
            # 방어+공격 (데미지에도 강화 배율 적용 가능)
            pure_power = int(power*modifier)
            target_hp_before = target.hp
            target.take_damage(pure_power+self.stageplayer.attack_power) 
            pure_defence = int((target_hp_before - target.hp)/10)
            player.gain_block(pure_defence)
            return f"복습을 통해 {pure_power+self.stageplayer.attack_power}만큼 피해를 주고 {pure_defence}만큼의 방어도를 얻었습니다."
        
        elif card.name == "교수님과의 식사":
            if target.name == "교수":
                target.hp = 0
                return "자네, 대학원생이 되지 않겠나?"
            else:
                pure_power = int(power*modifier)
                target.take_damage(pure_power+self.stageplayer.attack_power)
                return f"대상에게 {pure_power+self.stageplayer.attack_power}만큼의 피해를 입혔습니다."

        elif card.name == "과제 기한 임박":
            pure_power = int(power*modifier)
            if player.max_mp<=2:
                pure_power *=3
            target.take_damage(pure_power+self.stageplayer.attack_power)
            return f"최선의 일격! 피해를 {pure_power+self.stageplayer.attack_power}만큼 입혔습니다."

        elif card.name == "독기품은 공부":
            pure_power = int(power*modifier)
            attack_power = int(power*2.5)
            target.take_damage(attack_power+self.stageplayer.attack_power)
            target.apply_status(card.attribute, pure_power, 0)
            return f"독기 품은 공부로 {attack_power+self.stageplayer.attack_power}만큼의 피해를 주고 {pure_power}만큼의 독 위력을 부여했습니다."

        elif card.name == "기사회생":
            pure_power = int(power[0]*modifier)
            healthpoint = int(power[1]*modifier)
            if player.hp < healthpoint:
                pure_power *=2

            target.take_damage(pure_power+self.stageplayer.attack_power)
            return f"아슬아슬한 상황에 {pure_power+self.stageplayer.attack_power}만큼의 피해를 입혔습니다."


        # ⭐️ 2. 일반 타입별 로직 (위의 특화 로직이 없을 경우 기본값) ⭐️
        if card.card_type == "attack":
            # 일반 공격 카드
            return self._apply_generic_attack(card, player, target, modifier)
        
        if card.card_type == "effect": # 디버프/특수 효과 등
            # 순수 디버프 효과 값에도 강화 배율 적용
            if card.attribute in ["strength","vulnerable","frail"]:
                effect_value = power
                target.apply_buff(card.attribute, effect_value)            
            else:
                effect_value = []
                for i in power:
                    effect_value.append(int(i * modifier))
                target.apply_status(card.attribute, effect_value[0], effect_value[1]) # 속성을 상태 타입으로 사용
            return f"일반 {card.attribute} 효과로 {target.name}에게 강화된 {effect_value} 피해 도트를 적용했습니다."

        return f"대상 카드 '{card.name}'에 대한 로직이 정의되지 않았습니다."


    def _apply_generic_attack(self, card: 'NewCard', player: 'Player', target: 'Monster', modifier: float) -> str:
        """일반 공격 카드 로직 (특화 로직이 없을 때 사용)"""
        
        # 순수 공격량 계산 (기본 파워 + 플레이어 공격력) * 강화 배율
        # (Player 모델에 ad 속성이 있다면: damage = (card.power + player.ad) * modifier)
        damage = int(card.power * modifier) # ⭐️ modifier 적용
        
        # 몬스터의 take_damage 메서드가 block을 고려하여 최종 피해를 계산함.
        target.take_damage(damage+self.stageplayer.attack_power) 
        
        # 속성 기반 도트 데미지 적용
        if card.attribute in ["poison", "fire"]:
            dot_damage = int(card.power * 0.2 * modifier) # 파워의 일부에 강화 배율 적용
            target.apply_status(card.attribute, dot_damage, 3) 
            return f"일반 {card.attribute} 공격! {damage} 피해와 도트 피해를 입혔습니다."
            
        return f"일반 공격! {damage}의 피해를 입혔습니다."

    # card/service.py 내부 (CardService 클래스)

    def _calculate_damage(self, raw_damage: float, armor: int) -> int:
        """
        공격력과 방어력을 고려하여 최종 데미지를 계산합니다.
        
        Args:
            raw_damage: 기본 카드 파워에 강화 배율이 곱해진 데미지.
            armor: 대상(몬스터 또는 플레이어)의 현재 방어력(block).
            
        Returns:
            최종적으로 HP에 적용될 정수 형태의 피해량.
        """
        # 1. 방어력 차감: 최종 피해량 = 공격력 - 방어력
        final_damage = raw_damage - armor
        
        # 2. 방어력으로 막고 남은 방어력은 0으로 처리 (모델의 take_damage에서 처리됨)
        #    여기서는 최종 피해량만 계산합니다.
        
        # 3. 최소 데미지는 1로 설정 (일반적인 카드 게임 규칙)
        #    단, 방어력이 음수일 경우 (vulnerable 등) 피해량은 증가해야 하므로 max(1, ...)을 사용하지 않고
        #    방어력이 0보다 큰 경우에만 최소 데미지를 고려할 수 있으나,
        #    여기서는 최종 데미지 적용은 Player/Monster 모델의 take_damage 로직을 따릅니다.
        
        # 몬스터/플레이어 모델의 take_damage가 'amount'를 받아 block을 처리하므로,
        # CardService에서는 방어력 처리 없이 순수 공격량만 계산하여 모델에 전달하는 것이 더 깔끔합니다.
        # 하지만 질문하신 내용대로 방어력 시스템을 반영하는 경우, 이 로직은 모델과 중복될 수 있습니다.
        
        # ⭐️ 플레이어/몬스터 모델이 최종 방어 처리 (take_damage)를 담당하므로,
        # CardService는 **순수한 공격량**을 계산해서 전달하고, 모델 내부에서 방어력을 처리하는 것이 MVC에 적합합니다.
        
        # ⭐️ MVC 재정립: CardService는 '얼마나 때려야 하는지' (Attack Power)만 계산합니다.
        #    Player/Monster 모델이 '얼마나 맞을지' (Damage Reduction)를 처리합니다.

        return max(0, int(raw_damage)) # 순수 공격량만 정수로 반환 (0 미만은 없음)

    def _handle_self_card(self, card: 'NewCard', instance_data: dict, 
                        player: 'Player', modifier: float, instance_id: int) -> str: # ⭐️ modifier 인자 추가
        """대상이 플레이어(자신)인 카드의 특화 로직을 처리합니다."""
        
        power = card.power
        
        # ⭐️ 1. 카드 이름에 따른 특화 로직 (유동성 확보) ⭐️
        if card.name == "커피 마시기":
            # 특화 스킬 로직: 마나 및 버프 획득
            player.mp = player.mp+1 # 마나 1 회복 (강화 미적용)
            
            return f"커피를 마셔 마나를 1 회복했습니다."
            
        elif card.name == "샷추가 에스프레소":
            # 특화 스킬 로직: 마나 및 버프 획득
            pure_power = int(power * modifier)
            player.mp = player.mp+pure_power 
        #   player.mp -= 1 (다음턴)
            return f"에스프레소를 마셔 마나를 {pure_power} 회복했습니다. 쓴맛에 머리가 어지러워집니다..."

        elif card.name == "깊은 수면":
        #   player.mp += 4 (다음턴)
            return f"다음턴 관련 로직 필요"

        elif card.name == "수많은 과제":
            # 특화 방어 로직: 드로우
            pure_power = int(power * modifier)
            self.deck_manager.draw_card(pure_power)
            return f"카드를 {pure_power}장 드로우!"

        elif card.name == "공강":
            pure_power = int(power * modifier)
            player.max_mp += pure_power
            return f"푹 쉬어 최대 마나가 {pure_power} 증가했습니다!"
        
        elif card.name == "역할 분담":
            pure_power = int(power * modifier)
            player.hp = min(player.max_hp, player.hp + pure_power)
            selected_card = random.choice(["c020","c021","c022","c023"])
            self.deck_manager.remove_cards_from_battle_deck([instance_id])
            new_inst_id = self.deck_manager.add_card_to_battle_deck(selected_card,target_deck='hand')
            if instance_data['upgrade_level'] > 0: 
                self.deck_manager.upgrade_card(new_inst_id[0])
            return f"역할 분담을 하여 체력을 {pure_power} 회복하고 {self.deck_manager.card_manager.get_card_by_id(selected_card).name}을 얻었습니다."

        elif card.name == "불성실한 팀원":
            pure_power = int(power * modifier)
            for buff in card.attribute:
                player.apply_buff(buff,pure_power)
            self.deck_manager.remove_cards_from_battle_deck([instance_id])
            return f"불성실한 팀원으로 인해 답답해졌습니다."

        elif card.name == "담탐":
            pure_power = int(power * modifier)
            player.mp += pure_power
            self.deck_manager.add_card_to_battle_deck("c026",2,'discard')
            return f"담배로 인해 마나를 {pure_power} 얻었으나 연기가 자욱해졌습니다."

        elif card.name == "연기":
            return "아무것도 하지 않았습니다."

        elif card.name == "실습":
            pure_power = int(power * modifier)
            player.apply_buff('strength', pure_power)
            player.gain_block(int(pure_power*1.5))
            return f"앞으로의 상황에 대처할 수 있을 것 같습니다. 공격력 {pure_power}획득, 방어력 {int(pure_power*1.5)}획득"

        # ⭐️ 2. 일반 타입별 로직 (위의 특화 로직이 없을 경우 기본값) ⭐️
        if card.card_type == "defence":
            # 방어 카드
            return self._apply_generic_defense(card, player, modifier)
        
        elif card.card_type == "heal":
            # 회복 카드
            heal_amount = int(power * modifier) # ⭐️ modifier 적용
            player.hp = min(player.max_hp, player.hp + heal_amount)
            return f"HP를 {heal_amount}만큼 회복했습니다."

        elif card.card_type == "skill":
            return f"일반 스킬 '{card.name}'을(를) 사용했습니다. (로직 정의 필요)"

            

        return f"자신 대상 카드 '{card.name}'에 대한 로직이 정의되지 않았습니다."

    # card/service.py 내부 (CardService 클래스)

    def _apply_generic_defense(self, card: 'NewCard', player: 'Player', modifier: float) -> str: # ⭐️ modifier 인자 추가
        """일반 방어 카드 로직 (특화 로직이 없을 때 사용)"""
        block_gain = int(card.power * modifier) # ⭐️ modifier 적용
        player.gain_block(block_gain)
        return f"일반 방어! 방어도 {block_gain}를 획득했습니다."
    

    def _handle_target_all_enemies_card(self, card: 'NewCard', instance_data: dict, 
                                        player: 'Player', targets: List['Monster'], modifier: float) -> str:
        """
        대상이 모든 몬스터인 카드의 특화 로직을 처리합니다.
        targets는 BattleController로부터 전달받은 활성화된 몬스터 리스트입니다.
        """
        power = card.power
        damage_summary = []
        
        # ⭐️ 1. 카드 이름에 따른 특화 로직 (일괄 제출 예시) ⭐️
        if card.name == "뜨거운 감자":
            # 기본 파워에 강화 배율 적용
            if not isinstance(power, list) or len(power) < 2:
                return "오류: '뜨거운 감자' 카드는 power 필드가 [공격력, 도트피해] 리스트여야 합니다."
            # ⭐️ 강화 배율 적용 ⭐️
            pure_attack_power = int(power[0] * modifier)
            dot_damage_power = int(power[1] * modifier)

            for target_monster in targets:
                if target_monster.is_dead():
                    continue 

                target_monster.take_damage(pure_attack_power+self.stageplayer.attack_power)
            # ⭐️ attribute는 'fire'라고 가정 (화상 데미지 1턴 부여)
                target_monster.apply_status(card.attribute, dot_damage_power, 1) 
                damage_summary.append(f"{target_monster.name}에게 {pure_attack_power+self.stageplayer.attack_power} 피해, 화상 {dot_damage_power}")
                
            return f"뜨거운 감자로 모든 적에게 {pure_attack_power+self.stageplayer.attack_power}의 피해를 입히고 화상피해를 {dot_damage_power},1 부여했습니다. ({', '.join(damage_summary)})"

        elif card.name == "발표":
            pure_power = int(power * modifier)
            player.hp = min(player.max_hp, player.hp + pure_power)

            for target_monster in targets:
                if target_monster.is_dead():
                    continue # 죽은 몬스터는 건너뛰기
                target_monster.apply_status(card.attribute,0,int(pure_power/15))
                damage_summary.append(f"{target_monster.name}에게 약화 {int(pure_power/15)} 부여")
            return f"발표로 모든 적에게 약화를 {int(pure_power/15)} 부여했습니다. ({', '.join(damage_summary)})"


        elif card.name == "ppt 제작":
            pure_power = int(power * modifier)
            
            for target_monster in targets:
                if target_monster.is_dead():
                    continue # 죽은 몬스터는 건너뛰기
                target_monster.block = pure_power
            return f"발표로 모든 적의 방어력을 {pure_power} 로 만들었습니다. ({', '.join(damage_summary)})"

        elif card.name == "열정":
            pure_power = int(power * modifier)
            
            for target_monster in targets:
                if target_monster.is_dead():
                    continue # 죽은 몬스터는 건너뛰기
                target_monster.apply_status(card.attribute,pure_power,2)
            player.hp = min(player.max_hp, player.hp + pure_power)
            return f"발표로 모든 적에게 화상횟수를 2 부여하고 체력을 {pure_power}회복했습니다. ({', '.join(damage_summary)})"



        # ⭐️ 2. 일반 전체 공격 로직 ⭐️
        if card.card_type == "attack":
            # 광역 공격은 보통 단일 공격보다 위력이 약하게 조정됨 (예: 0.5배)
            base_damage = power * modifier
            pure_attack_power = int(base_damage * 0.5) 
            
            for target_monster in targets:
                if target_monster.is_dead():
                    continue
                    
                target_monster.take_damage(pure_attack_power)
                damage_summary.append(f"{target_monster.name}에게 {pure_attack_power} 피해")
                
            return f"일반 광역 공격! 모든 적에게 {pure_attack_power}의 피해를 입혔습니다. ({', '.join(damage_summary)})"

        return f"전체 대상 카드 '{card.name}'에 대한 로직이 정의되지 않았습니다."