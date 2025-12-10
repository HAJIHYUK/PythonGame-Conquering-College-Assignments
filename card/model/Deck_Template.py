from __future__ import annotations
# card/deck_model.py (또는 card/model.py에 추가)

import random
from typing import List, Optional, Any, Dict, Tuple

# CardManager는 실제로 임포트해야 합니다.
from card.data.Card_Loading import CardManager 
# NewCard도 실제로 임포트해야 합니다.
from .Card_Template import NewCard 

class DeckManager:
    """
    플레이어의 덱(Deck), 손패(Hand), 버려진 카드(Discard Pile)를 관리합니다.
    """
    def __init__(self, card_manager: CardManager):
        # CardManager를 주입받아 모든 카드 데이터에 접근
        self.card_manager = card_manager

        # 전투 외부 덱 리스트
        self.master_deck_ids: List[int] = []
        
        # 1. 고유 인스턴스 ID 생성 카운터
        self.next_instance_id = 1 

        # 2. ⭐️ 모든 개별 카드 인스턴스 데이터 저장소 ⭐️
        # Key: 고유 인스턴스 ID (예: 1, 2, 3...)
        # Value: { 'card_id': 'C001', 'upgrade_level': 0, 'modifier': 1.0 }
        self.card_instances = {}
        
        # 덱 관련 리스트 (card_id만 저장)
        self.deck: List[int] = []         # 현재 덱 (섞여 있음)
        self.hand: List[int] = []         # 현재 손패
        self.discard_pile: List[int] = [] # 버려진 카드
        self.selected_card: List[int] = []# 선택된 카드

        # 초기 덱 구성을 위한 카드 ID 리스트 (하드코딩 또는 설정 파일에서 로드)
        # self.starting_deck_ids: List[str] = [] 
        
        self._set_initial_master_deck()       
               #전투중 사용할 덱 생성

    def _set_initial_master_deck(self):
        """
        [외부] 초기 게임 시작 시 플레이어가 기본으로 소유하는 덱을 설정합니다.
        (이것은 전투 시작 전 상점/컬렉션 등에서 변경될 수 있습니다.)
        """
        # ⭐️ 임시 초기 덱 설정 (이것이 플레이어의 영구 덱입니다.)
        self.master_deck_ids: List[int] = []
        ids = [["c001"] * 5,
               ["c003"] * 3,
               ["c006"] * 2
               ]
        for str in ids:
            self.append_cards(str)
        print(f"마스터 덱({len(self.master_deck_ids)}장)이 설정되었습니다.")

    def append_cards(self, card_ids: List[str] = None ):

        if card_ids is None: return

        for card_base_id in card_ids:
            # 0. 카드 id 유무 확인
            base_card = self.card_manager.get_card_by_id(card_base_id)
            if not base_card:
                print(f"경고: 기본 카드 ID '{card_base_id}'를 찾을 수 없습니다. 추가하지 않습니다.")
                continue
            # 1. 새 인스턴스 ID를 할당
            instance_id = self.next_instance_id
            self.next_instance_id += 1
            
            # 2. 인스턴스 데이터 저장 (강화 레벨 초기값 0)
            self.card_instances[instance_id] = {
                'card_id': card_base_id,
                'name': base_card.name,
                'upgrade_level': 0, 
                'modifier': 1.0
            }
            
            print(f"[DEBUG] Adding card: {card_base_id} (Instance ID: {instance_id})") # 디버그 로그

            # 3. 마스터 덱에 인스턴스 ID 저장
            self.master_deck_ids.append(instance_id)
    
    def random_card_rarity(self, rarity:str="common", count:int=1):
        """
        특정 희귀도의 카드 중 랜덤으로 뽑아옵니다.
        기본 common, 1
        뽑아온 랜덤 카드는 card_id(str)의 리스트 형태로 제공됩니다.
        """
        card_base = []
        for card_obj in self.card_manager.get_all_cards():
            if card_obj == None:
                continue
            card_id = card_obj.card_id
            card_rarity = card_obj.rarity
            if card_rarity == None and (card_id not in ["c020","c021","c022","c023","c026"]):
                card_base.append(card_id)
            elif (card_rarity == rarity) and (card_id not in ["c020","c021","c022","c023","c026"]):
                card_base.append(card_id)

        card_return = []
        if not card_base:
            return [] # 추출할 카드가 없으면 빈 리스트 반환
            
        for _ in range(count): # count는 정수이므로 range()를 사용해야 합니다.
            random_index = random.randint(0, len(card_base) - 1) # ⭐️ 인덱스 범위 수정 (max 인덱스는 len-1)
            card_return.append(card_base[random_index]) # ⭐️ 리스트 대신 append 사용
            
        return card_return

#####################
#      (전투중)     #
#####################
    def start_battle(self):
        """
        [외부 -> 내부] 전투 시작 시 마스터 덱을 복사하여 내부 전투 덱을 준비합니다.
        이 메서드는 BattleController가 전투 시작 시 호출해야 합니다.
        """
        # 마스터 덱을 복사하여 내부 덱으로 사용
        self.deck = list(self.master_deck_ids)
        self.hand = []
        self.discard_pile = []
        self.shuffle_deck()
        print(f"[DEBUG] Shuffled deck: {self.deck}") # 셔플 확인용 로그
        print(f"전투 덱을 마스터 덱({len(self.deck)}장)으로 준비 완료했습니다.")

    def end_battle_cleanup(self):
        """
        [내부] 전투 종료 시, 내부 덱 상태를 완전히 초기화합니다.
        """
        # 1. 모든 카드를 전투 덱에서 제거합니다.
        #    (사용되지 않은 손패, 드로우 덱, 버린 카드 모두 비웁니다.)
        self.deck = []         
        self.hand = []         
        self.discard_pile = [] 
        
        # 2. 선택된 카드 목록도 비웁니다.
        self.selected_card = []
        
        # 참고: self.master_deck_ids (외부 덱)는 건드리지 않습니다.
        print("DeckManager: 전투 내부 덱 상태 초기화 완료.")

# 덱과 카드관련 #

    def shuffle_deck(self):
        """현재 덱을 섞습니다."""
        random.shuffle(self.deck)

    # ⭐️ get_hand_cards 반환 타입 및 로직 변경
    def get_hand_cards(self) -> List[tuple['NewCard', dict]]:
        """손패에 있는 모든 카드의 (NewCard 객체, 강화 데이터) 쌍을 반환합니다."""
        card_data_pairs = []
        for instance_id in self.hand:
            instance_data = self.card_instances.get(instance_id)
            if instance_data:
                base_card = self.card_manager.get_card_by_id(instance_data['card_id'])
                if base_card:
                    card_data_pairs.append((instance_id,base_card, instance_data))
        return card_data_pairs

    def get_all_master_card_instances(self) -> List[tuple[int, 'NewCard', dict]]:
        """마스터 덱에 있는 모든 카드의 인스턴스 정보를 반환합니다."""
        all_instances = []
        for instance_id in self.master_deck_ids:
            instance_data = self.card_instances.get(instance_id)
            if instance_data:
                base_card = self.card_manager.get_card_by_id(instance_data['card_id'])
                if base_card:
                    all_instances.append((instance_id, base_card, instance_data))
        return all_instances

# ⭐️ draw_card 반환 타입 변경 (NewCard와 강화 데이터 쌍)
# DeckManager 내부 (draw_card 수정 - 안전성 강화)

    def draw_card(self, num_cards: int = 1) -> List[tuple[int, 'NewCard', dict]]: # ⭐️ 반환 타입 수정 (instance_id 포함)
        drawn_cards: List[tuple[int, 'NewCard', dict]] = []
        
        for _ in range(num_cards):
            if not self.deck:
                self.reshuffle_discard_pile() 
                if not self.deck:
                    break # 덱이 완전히 비었으면 종료

            # ⭐️ 1. 선택된 카드가 덱에 있고, 덱에서 제거할 수 있을 때만 우선 드로우 ⭐️
            instance_id = None
            if self.selected_card and self.selected_card[0] in self.deck:
                instance_id = self.selected_card.pop(0)
                self.deck.remove(instance_id) # 덱에서 선택된 카드를 제거
            else:
                # 2. 일반 드로우
                instance_id = self.deck.pop(0) 

            self.hand.append(instance_id)
            
            # 3. 카드 정보 반환 (get_hand_cards 로직과 일치시킴)
            instance_data = self.card_instances.get(instance_id)
            if instance_data:
                base_card = self.card_manager.get_card_by_id(instance_data['card_id'])
                if base_card:
                    # ⭐️ (instance_id, base_card, instance_data) 튜플로 반환 ⭐️
                    drawn_cards.append((instance_id, base_card, instance_data)) 
                    
        return drawn_cards

    def reshuffle_discard_pile(self):
        """버려진 카드를 덱으로 옮기고 섞습니다."""
        if self.discard_pile:
            self.deck.extend(self.discard_pile)
            self.discard_pile = []
            self.shuffle_deck()
            print(f"버려진 카드({len(self.deck)}장)를 덱으로 섞었습니다.")

    def play_card(self, card_id: int):
        """
        손패에서 카드를 사용합니다.
        (실제 효과 적용은 CardService에서 담당)
        사용 후 해당 카드를 버려진 카드 더미로 옮깁니다.
        """
        if card_id in self.hand:
            self.hand.remove(card_id)
            self.discard_pile.append(card_id)
            print(f"카드 ID {card_id}를 사용하고 버려진 카드 더미로 이동시켰습니다.")
            return True
        return False
        
    def end_turn_cleanup(self):
        """턴 종료 시, 남은 손패를 버려진 카드 더미로 옮깁니다."""
        self.discard_pile.extend(self.hand)
        self.hand = []
        print(f"손패 {len(self.discard_pile)}장을 버려진 카드 더미로 옮겼습니다.")

#     카드 추가     #

    def add_card_to_battle_deck(self, card_id: str, count: int = 1, target_deck: str = 'deck') -> List[int]:
        """
        [전투 전용] 마스터 덱에 영향을 주지 않고 현재 전투 덱에만 카드 인스턴스를 추가합니다.
        
        Args:
            card_id (str): 추가할 카드의 기본 ID (예: "C001").
            count (int): 추가할 카드 수량.
            target_deck (str): 카드를 넣을 전투 덱 부분 ('deck' (드로우 덱) 또는 'hand' (손패)).
            
        Returns:
            List[int]: 새로 생성되어 추가된 카드 인스턴스 ID 리스트.
        """
        
        new_instance_ids = []
        for _ in range(count):
            # 1. ⭐️ 새로운 카드 인스턴스 생성 및 데이터 저장 ⭐️
            new_instance_id = self._create_new_card_instance(card_id)
            new_instance_ids.append(new_instance_id)
            
            # 2. ⭐️ 마스터 덱에 추가하지 않음 (전투 전용 카드이므로) ⭐️
            # self.master_deck.append(new_instance_id) # 이 코드를 실행하지 않음!
            
            # 3. 전투 덱의 원하는 위치에 추가
            if target_deck == 'hand':
                self.hand.append(new_instance_id)
                print(f"정보: 인스턴스 ID {new_instance_id} ({card_id})가 손패에 추가되었습니다.")
            
            elif target_deck == 'deck':
                # 드로우 덱에 추가 (보통 맨 위에 넣기 위해 insert(0)를 사용하지만, 여기서는 무작위성을 위해 append 사용)
                self.deck.append(new_instance_id) 
                print(f"정보: 인스턴스 ID {new_instance_id} ({card_id})가 드로우 덱에 추가되었습니다.")
            
            elif target_deck == 'discard':
                # 드로우 덱에 추가 (보통 맨 위에 넣기 위해 insert(0)를 사용하지만, 여기서는 무작위성을 위해 append 사용)
                self.discard_pile.append(new_instance_id) 
                print(f"정보: 인스턴스 ID {new_instance_id} ({card_id})가 드로우 덱에 추가되었습니다.")
                
            else:
                # 기본값으로 드로우 덱에 추가
                self.deck.append(new_instance_id)
                print(f"경고: 알 수 없는 대상 덱 '{target_deck}'. 드로우 덱에 추가했습니다.")

        return new_instance_ids


    def _create_new_card_instance(self, card_base_id: str) -> int:
        """
        새로운 카드 인스턴스 ID를 생성하고 card_instances에 기록합니다.
        """
        # 0. 기본 카드 정보 조회 (존재 여부 확인 및 이름 추출)
        base_card = self.card_manager.get_card_by_id(card_base_id)
        if not base_card:
            raise ValueError(f"기본 카드 ID '{card_base_id}'를 찾을 수 없습니다.")

        # 1. 고유 인스턴스 ID 할당
        instance_id = self.next_instance_id
        self.next_instance_id += 1

        # 2. 인스턴스 데이터 저장
        self.card_instances[instance_id] = {
            'card_id': card_base_id,
            'name': base_card.name,
            'upgrade_level': 0, 
            'modifier': 1.0
        }
        
        return instance_id
#     카드 제거     #

    def remove_cards_from_battle_deck(self, card_ids: List[int] = None) -> List[int]:
        """
        [내부] 현재 전투 덱(손패, 드로우 덱, 버려진 카드)에서 지정된 카드들을 안전하게 지웁니다.
        
        Args:
            card_ids: 제거할 카드의 ID 리스트. None이면 self.selected_card를 사용합니다.
            
        Returns:
            성공적으로 제거된 카드의 ID 리스트.
        """
        if card_ids is None:
            card_ids = self.selected_card

        if not card_ids:
            print("경고: 제거할 카드 ID가 지정되지 않았거나 선택된 카드가 없습니다.")
            return []

        removed_ids = []
        
        # 1. 제거해야 할 각 카드 ID의 개수를 계산
        remove_counts = {}
        for card_id in card_ids:
            remove_counts[card_id] = remove_counts.get(card_id, 0) + 1
            
        # 2. 제거 대상이 될 수 있는 내부 덱 리스트들 (우선순위: 손패 -> 덱 -> 버려진 카드)
        deck_parts = {
            '손패(hand)': self.hand,
            '드로우 덱(deck)': self.deck,
            '버려진 카드(discard_pile)': self.discard_pile
        }
        
        # 3. 안전하게 카드를 제거합니다.
        for card_id, count_to_remove in remove_counts.items():
            count_removed = 0
            
            # 덱 파트(hand, deck, discard) 순서대로 제거를 시도합니다.
            for part_name, card_list in deck_parts.items():
                
                # 이 리스트에서 제거해야 하는 수량 (전체 필요한 수량 - 이미 제거된 수량)
                needed_from_here = count_to_remove - count_removed
                if needed_from_here <= 0:
                    break # 이미 필요한 만큼 제거했으면 다음 카드 ID로 이동
                    
                # 현재 리스트에서 제거할 수 있는 최대 횟수
                current_removable_count = card_list.count(card_id)
                
                # 이 리스트에서 실제로 제거할 수 있는 횟수 (남은 제거 필요 수량과 현재 리스트의 카드 수 중 작은 값)
                actual_remove_count = min(current_removable_count, needed_from_here)
                
                if actual_remove_count > 0:
                    for _ in range(actual_remove_count):
                        card_list.remove(card_id) # ⭐️ list.remove()를 사용하여 한 장씩 제거
                        removed_ids.append(card_id)
                        count_removed += 1
                    print(f"정보: '{card_id}' {actual_remove_count}장을 {part_name}에서 제거했습니다.")
                
            if count_removed < count_to_remove:
                print(f"경고: '{card_id}' {count_to_remove}장 중 {count_removed}장만 제거되었습니다. 내부 덱에 충분한 카드가 없습니다.")

        # 4. 카드를 성공적으로 제거했으므로, selected_card 목록을 업데이트합니다.
        # removed_ids에 포함된 카드는 선택 목록에서도 제거합니다.
        if self.selected_card:
            # 제거된 ID와 일치하지 않는 카드만 다시 선택 목록에 남깁니다. (선택 목록 초기화 방지)
            new_selected = []
            
            # removed_ids를 딕셔너리로 만들어 효율적으로 처리합니다.
            removed_counts = {}
            for cid in removed_ids:
                removed_counts[cid] = removed_counts.get(cid, 0) + 1
                
            for cid in self.selected_card:
                if removed_counts.get(cid, 0) > 0:
                    removed_counts[cid] -= 1 # 제거 횟수 차감
                else:
                    new_selected.append(cid) # 제거되지 않은 카드는 다시 선택 목록에 추가
                    
            self.selected_card = new_selected
            
        return removed_ids
#####################
#      (보유중)     #
#####################


    # DeckManager 내부 (swap_cards 수정)

    def swap_cards(self, card_ids: List[int] = None):
        """
        [외부] 덱에서 1장의 카드(인스턴스 ID)를 제거하고, 1장의 카드(기본 ID)를 추가하며 강화 레벨을 이월합니다.
        Args: card_ids = [제거할 인스턴스 ID (int), 추가할 기본 카드 ID (str)]
        """
        if card_ids is None or len(card_ids) != 2:
            print("잘못된 카드 id 개수 (card_swap)")
            return

        inst_id_to_delete = card_ids[0]
        base_id_to_append = card_ids[1] # ⭐️ 주의: 이 값은 str이어야 합니다!

        # 1. 강화 정보 임시 저장
        card_instance_data = self.card_instances.get(inst_id_to_delete)
        if not card_instance_data:
            print(f"오류: 제거 대상 인스턴스 ID {inst_id_to_delete}를 찾을 수 없습니다.")
            return

        # 2. 기존 카드 제거 (List[int]로 감싸서 전달)
        self.remove_cards([inst_id_to_delete])

        # 3. 새 카드 추가 (append_cards는 List[str]을 인자로 기대함)
        self.append_cards([base_id_to_append])

        # 4. 새로 추가된 카드의 인스턴스 ID 획득 (가장 마지막에 추가된 ID)
        new_inst_id = self.master_deck_ids[-1]

        # 5. 강화 이월 (제거된 카드의 레벨만큼 새 카드를 강화)
        old_level = card_instance_data['upgrade_level']

        if old_level > 0:
            for _ in range(old_level):
                self.upgrade_card(new_inst_id)
            print(f"스왑 완료: {old_level} 레벨의 강화가 새 카드({base_id_to_append})에 이월되었습니다.")

# DeckManager 내부 (upgrade_card 수정)

    def upgrade_card(self, instance_id: int):
        instance_data = self.card_instances.get(instance_id)

        if not instance_data:
            print(f"오류: 인스턴스 ID {instance_id}를 찾을 수 없어 강화할 수 없습니다.")
            return
            
        base_card = self.card_manager.get_card_by_id(instance_data['card_id'])

        # 1. 강화 불가능 카드 처리 (modifier == None인 경우)
        if base_card.modifier is None:
            print(f"카드 {base_card.name}은(는) 강화할 수 없는 카드입니다.")
            return

        # 2. 강화 횟수 제한 로직
        if (instance_data['upgrade_level'] > 0) and (base_card.card_id != "c016"):
            print(f"카드 {instance_data['name']}은(는) 이미 강화되었습니다.")
            return
        
        # 3. 강화 적용 (c016은 무한 강화, 나머지는 1회만 가능)
        instance_data['upgrade_level'] += 1
        
        # 배율 업데이트: 1.0 + (레벨 * 기본 카드의 modifier 값)
        instance_data['modifier'] = 1.0 + (instance_data['upgrade_level'] * base_card.modifier) 
        
        print(f"카드 {instance_data['name']}이(가) 레벨 {instance_data['upgrade_level']}로 강화되었습니다. 배율: {instance_data['modifier']:.2f}") # 소수점 둘째 자리까지 출력

#     카드 제거     #

    def remove_cards(self, card_ids: List[int] = None):
        """
        [외부] 마스터 덱 안에서 지정된 카드들을 안전하게 지우고, 성공적으로 지워진 ID 리스트를 반환합니다.
        """
        if card_ids is None:
            # 인자가 없으면 선택된 카드를 지우는 것을 기본 동작으로 설정
            card_ids = self.selected_card
            
        if not card_ids:
            print("경고: 제거할 카드 ID가 지정되지 않았거나 선택된 카드가 없습니다.")
            return []

        removed_ids = []
        
        for inst_id in card_ids:
            # 1. 마스터 덱에 해당 인스턴스 ID가 있는지 확인
            if inst_id in self.master_deck_ids:
                self.master_deck_ids.remove(inst_id)
                
                # 2. ⭐️ card_instances 딕셔너리에서 데이터 제거 (필수)
                if inst_id in self.card_instances:
                    card_name = self.card_instances[inst_id].get('name', 'Unknown')
                    del self.card_instances[inst_id]
                    removed_ids.append(inst_id)
                    print(f"정보: 인스턴스 ID {inst_id} ({card_name})를 마스터 덱에서 제거했습니다.")
                else:
                    # 데이터베이스에 없는 경우 (오류 상황)
                    print(f"경고: 인스턴스 ID {inst_id}는 card_instances에 없습니다.")
            else:
                print(f"정보: 인스턴스 ID {inst_id}는 마스터 덱에 없습니다. 제거하지 않습니다.")

        # 카드를 성공적으로 제거했으므로, selected_card 목록에서 제거된 항목 정리
        self.selected_card = [cid for cid in self.selected_card if cid not in removed_ids]
        return removed_ids
        
    def toggle_card_selection(self, card_id: int):
        """
        선택된 카드 리스트에서 특정 카드를 추가하거나 제거합니다.
        (손패/덱/버린 카드 등 어떤 곳에 있는 카드를 선택했는지에 따라 로직 추가 필요)
        """
        # 현재는 선택 리스트에만 추가/제거하는 기본 로직입니다.
        if card_id in self.selected_card:
            self.selected_card.remove(card_id)
            print(f"선택 해제: {card_id}")
        else:
            self.selected_card.append(card_id)
            print(f"선택: {card_id}")
            
    # ---------------------------------------------------------------------
    # UI에서 선택을 완료하고, 특정 영역의 카드를 선택했는지 확인하는 메서드 추가
    # ---------------------------------------------------------------------

    def card_swap(self, card_ids: List[int] = None, ):
        if len(card_ids) >2 or len(card_ids) == 0:
            print("잘못된 카드 id 개수 (card_swap)")
            return
        card_upgrade = self.card_instances.get(card_ids[0])
        self.remove_cards(card_ids[0])
        self.append_cards(card_ids[1])
        for i in card_upgrade:
            self.upgrade_card(self.card_instances[self.next_instance_id-1])
        

        

    def get_selected_card_objects(self) -> List['NewCard']:
        """선택된 카드 ID들을 기반으로 NewCard 객체 리스트를 반환합니다."""
        return [self.card_manager.get_card_by_id(cid) for cid in self.selected_card]

    def clear_selection(self):
        """모든 선택된 카드를 초기화합니다."""
        self.selected_card = []

#        정보 확인       #

    def get_hand_cards(self) -> List[tuple[int, 'NewCard', dict]]:
        """손패에 있는 모든 카드의 (인스턴스 ID, NewCard 객체, 강화 데이터) 쌍을 반환합니다."""
        card_data_tuples = []
        
        # self.hand에는 인스턴스 ID (int)만 들어있음
        for instance_id in self.hand:
            instance_data = self.card_instances.get(instance_id)
            if instance_data:
                base_card = self.card_manager.get_card_by_id(instance_data['card_id'])
                
                # ⭐️ 인스턴스 ID를 첫 번째 요소로 추가하여 반환
                if base_card:
                    card_data_tuples.append((instance_id, base_card, instance_data))
                    
        return card_data_tuples
    
    def get_all_master_card_instances(self) -> List[tuple[int, 'NewCard', dict]]:
        """마스터 덱에 있는 모든 카드의 인스턴스 정보를 반환합니다."""
        all_instances = []
        for instance_id in self.master_deck_ids:
            instance_data = self.card_instances.get(instance_id)
            if instance_data:
                base_card = self.card_manager.get_card_by_id(instance_data['card_id'])
                if base_card:
                    all_instances.append((instance_id, base_card, instance_data))
        return all_instances

    def card_inf(self,initial_id: int = None):
        """
        카드의 정보를 리스트 형태로 불러옵니다.
        이름(str)[0], 비용(int)[1], 설명(str)[2], 희귀도(str)[3], 속성(불/독)(str)[4],
        강화 배율(int)[5], 강화 단계(int)[6],강화 배율*강화 단계(float)[7],
        이미지 경로(str)[8], 희귀도(파일경로)(str)[9]
        """
        if initial_id == None or initial_id not in self.master_deck_ids:
            return "덱에 id가 없는 오류(card_inf)"
        instance_data = self.card_instances.get(initial_id)
        card_get = self.card_manager.get_card_by_id(instance_data['card_id'])
        return [card_get.card_id, card_get.cost, card_get.description, card_get.rarity,
                card_get.attribute, card_get.modifier,
                instance_data['upgrade_level'], instance_data['modifier'],
                card_get.image_path, f"card/data/cards/card_rare/{card_get.rarity}.png"]

####세이브 및 로딩 관련####

    def to_dict(self) -> Dict[str, Any]:
        """
        DeckManager의 모든 영구 상태를 딕셔너리로 직렬화합니다.
        """
        return {
            "master_deck_ids": self.master_deck_ids, # List[int] (인스턴스 ID)
            "card_instances": self.card_instances, # Dict[int, Dict] (강화 정보)
            "next_instance_id": self.next_instance_id,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any], card_manager: 'CardManager'):
        """
        저장된 데이터로부터 새로운 DeckManager 객체를 생성합니다.
        """
        # 1. CardManager는 StageController/StageService에서 생성하여 전달받음
        dm = cls(card_manager=card_manager)
        
        # 2. 저장된 상태 복구
        dm.master_deck_ids = data.get("master_deck_ids", [])
        dm.card_instances = data.get("card_instances", {})
        dm.next_instance_id = data.get("next_instance_id", 1)
        
        # 3. 전투 덱 (deck, hand, discard)은 비어있는 상태로 유지 (전투 전용 상태)
        
        return dm

    def __str__(self):
        return (f"마스터 덱: {len(self.master_deck_ids)}장 | "
                f"전투 덱(남은 덱): {len(self.deck)}장 | 손패: {len(self.hand)}장 | 버린 카드: {len(self.discard_pile)}장")
    