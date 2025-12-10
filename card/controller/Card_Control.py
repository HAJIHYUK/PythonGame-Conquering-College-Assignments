# card/controller/Card_Control.py

"""
================================================================================
[UI 팀 친구를 위한 CardController 사용 설명서]

이건 전투랑 상관없이 "내 덱 구경하기"나 "카드 도감" 볼 때 쓰는 리모컨이야.

1. [준비] 컨트롤러 만들기
   ------------------------------------------------------------
   # ⭐️ 중요: StageController가 가지고 있는 deck_manager를 뺏어와야 함!
   # (그래야 내 진짜 덱을 보여줄 수 있어)
   deck_mgr = stage_controller.deck_manager 
   self.card_controller = CardController(deck_mgr)


2. [내 덱 보기] "내가 가진 카드 다 보여줘!"
   ------------------------------------------------------------
   my_cards = self.card_controller.get_my_deck_info()
   
   for card in my_cards:
       print(card['name'])          # 카드 이름
       print(card['description'])   # 카드 설명
       print(card['upgrade_level']) # 강화 레벨
       print(card['rarity'])        # 희귀도 (common, rare...)
       print(card['image_path'])    # 이미지 경로
       # 화면에 리스트로 쫙 뿌려주면 됨!


3. [도감 보기] "게임에 있는 모든 카드 보여줘!"
   ------------------------------------------------------------
   all_cards = self.card_controller.get_all_cards_info()
   # 이것도 for문 돌려서 화면에 그리면 끝.

================================================================================
"""

from typing import List, Optional

try:
    from card.model.Deck_Template import DeckManager
    from card.data.Card_Loading import CardManager
    from card.model.Card_Template import NewCard
except ImportError:
    pass

class CardController:
    """
    [UI 팀을 위한 CardController 사용 설명서]

    전투 외 상황에서 카드를 관리하거나 정보를 조회할 때 사용하는 컨트롤러입니다.
    (예: '내 덱 보기' 화면, '카드 도감' 화면)

    1. [초기화]
       # StageController 등에서 이미 생성된 deck_manager를 받아서 쓰는 것이 좋습니다.
       controller = CardController(existing_deck_manager)

    2. [내 덱 보기]
       my_cards = controller.get_my_deck_info()
       # [{'name': '타격', 'power': 6, 'upgrade': 1}, ...]

    3. [모든 카드 보기] (도감)
       all_cards = controller.get_all_cards_info()
    """

    def __init__(self, deck_manager: Optional[DeckManager] = None):
        self.deck_manager = deck_manager
        
        # 만약 deck_manager 없이 생성되었다면 (단순 도감 조회용) 임시 생성
        if not self.deck_manager and 'CardManager' in globals():
            self.card_manager = CardManager()
            # 주의: 이 경우 마스터 덱은 비어있음
            self.deck_manager = DeckManager(card_manager=self.card_manager) 

    def get_my_deck_info(self) -> List[dict]:
        """
        현재 플레이어가 보유한 덱(마스터 덱)의 정보를 반환합니다.
        
        [반환값 예시]
        [
            {
                "instance_id": 1,
                "name": "벼락치기",
                "cost": 1,
                "description": "적에게 피해를 줍니다.",
                "rarity": "common",
                "upgrade_level": 1,
                "modifier": 1.25,
                "image_path": "..."
            },
            ...
        ]
        """
        if not self.deck_manager: return []

        # DeckManager.get_all_master_card_instances() 사용
        cards = self.deck_manager.get_all_master_card_instances()
        
        info_list = []
        for inst_id, card_obj, data in cards:
            info_list.append({
                "instance_id": inst_id,
                "name": card_obj.name,
                "cost": card_obj.cost,
                "description": card_obj.description,
                "rarity": card_obj.rarity,
                "upgrade_level": data.get('upgrade_level', 0),
                "modifier": data.get('modifier', 1.0),
                "image_path": card_obj.image_path
            })
        return info_list

    def get_all_cards_info(self) -> List[dict]:
        """
        게임에 존재하는 모든 카드의 정보를 반환합니다. (도감용)
        
        [반환값 예시]
        [
            {
                "name": "벼락치기",
                "cost": 1,
                "description": "...",
                "rarity": "common",
                "image_path": "..."
            },
            ...
        ]
        """
        if not self.deck_manager or not self.deck_manager.card_manager:
            return []
            
        try:
            all_cards = self.deck_manager.card_manager.get_all_cards()
            info_list = []
            for card in all_cards:
                if card:
                    info_list.append({
                        "name": card.name,
                        "cost": card.cost,
                        "description": card.description,
                        "rarity": card.rarity,
                        "image_path": card.image_path
                    })
            return info_list
        except AttributeError:
            return [{"error": "CardManager에 get_all_cards 메서드가 없습니다."}]
