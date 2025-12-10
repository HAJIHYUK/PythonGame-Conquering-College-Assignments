from __future__ import annotations
import json
import os

from card.model.Card_Template import NewCard
class CardManager:
    """
    JSON 파일에서 모든 카드 데이터를 로드하고 관리합니다.
    """
    def __init__(self, json_file_path: str = 'card/data/cards.json'):
        self.cards = {}  # {card_id: Card 객체} 형태로 저장
        self.json_file_path = json_file_path
        self._load_cards()

    def reset_cards_to_initial_data(self):
        """
        JSON 파일을 제거하고 초기 하드코딩된 데이터로 재설정 후 로드합니다.
        """
        
        print("--- 카드 데이터 초기화 시작 ---")
        
        # 1. 기존 JSON 파일 삭제 
        if os.path.exists(self.json_file_path):
            os.remove(self.json_file_path)
            print(f"✅ 기존 파일 삭제 완료: {self.json_file_path}")
        else:
            print(f"⚠️ 파일이 이미 존재하지 않습니다: {self.json_file_path}")

        # 2. 초기 데이터 생성 및 새 JSON 파일 저장
        # _load_cards를 호출하면, 파일이 없으므로 자동적으로 초기 데이터가 생성되고 저장됩니다.
        
        # 3. 메모리 데이터 초기화
        self.cards = {}
        
        # 4. _load_cards() 호출을 통해 초기 데이터 생성, 저장 및 메모리 로드
        self._load_cards()
        
        print("--- 카드 데이터 초기화 및 재로딩 완료 ---")

    def _load_cards(self):
        """
        JSON 파일에서 카드 데이터를 로드하고, 누락된 하드코딩 데이터를 추가합니다.
        """
        initial_cards_data = self._create_initial_card_data()
        
        # 1. 파일이 없으면 초기 데이터를 저장하고 로드합니다.
        if not os.path.exists(self.json_file_path):
            print(f"경고: {self.json_file_path} 파일이 없습니다. 초기 데이터 {len(initial_cards_data)}개를 생성하고 저장합니다.")
            self._save_cards_to_json(list(initial_cards_data.values())) # 리스트 형태로 저장
            json_data = list(initial_cards_data.values())

        # 2. 파일이 있으면 로드합니다.
        else:
            with open(self.json_file_path, 'r', encoding='utf-8') as f:
                json_data = json.load(f)
        
        
        # 3. JSON 데이터 (현재 4장)와 하드코딩 데이터 (현재 5장)를 비교합니다.
        json_card_ids = {data['card_id'] for data in json_data}
        initial_cards_ids = set(initial_cards_data.keys())
        
        new_card_ids = initial_cards_ids - json_card_ids # 하드코딩에만 있는 카드 ID 찾기 (1장)
        
        # 4. 누락된 카드가 있다면 JSON 데이터에 추가합니다.
        if new_card_ids:
            print(f"정보: JSON 파일에 {len(new_card_ids)}장의 새 카드가 발견되었습니다. 추가합니다.")
            
            for card_id in new_card_ids:
                json_data.append(initial_cards_data[card_id])
            
            # 5. JSON 파일 업데이트 및 저장 (매우 중요)
            self._save_cards_to_json(json_data)
        
        # 6. 최종 데이터를 NewCard 객체로 변환하여 메모리에 로드합니다.
        for card_data in json_data:
            card = NewCard(**card_data)
            self.cards[card.card_id] = card #이게 카드 객체 
            
    def _create_initial_card_data(self) -> dict[str, dict]:
        """
        초기 카드 데이터 30장을 하드코딩하여 리스트로 반환합니다. 
        실제 프로젝트에서는 여기에 30장 모두 정의해야 합니다.
        """
        # 위의 예시 카드 데이터를 Card 객체로 생성합니다.
        card_infos = {
            "c001": NewCard("c001","벼락치기",4,"attack",100,"적에게 100의 피해를 줍니다.").to_json_data(),
            "c002": NewCard("c002","게임 권유하기",5,"effect",-6,"적의 공격력이 6 감소합니다.",attribute='strength',rarity="rare",modifier=1/3).to_json_data(),
            "c003": NewCard("c003","밤샘 공부",2,"defence",8,"8의 방어도를 얻습니다.","self").to_json_data(),
            "c004": NewCard("c004","커피 마시기",0,"skill",1,"이번 턴에 사용할 에너지를 1 얻습니다.","self",rarity="uncommon", modifier=None).to_json_data(),
            "c005": NewCard("c005","샷추가 에스프레소",0,"skill",2,"이번 턴에 사용할 에너지를 2 얻고 약화를 1 얻습니다.","self",rarity="rare",modifier=0.5).to_json_data(),
            "c006": NewCard("c006","복습",7,"attack",100,"적에게 100의 피해를 주고, 피해량/20만큼의 방어도를 얻습니다.").to_json_data(),
            "c007": NewCard("c007","목표 설정",1,"effect",50,"대상의 방어력이 50 줄어듭니다.",attribute="vulnerable",rarity="rare",modifier=0.4).to_json_data(),
            "c008": NewCard("c008","깊은 수면",2,"skill",4,"다음턴에만 에너지를 4 얻습니다.","self").to_json_data(),
            "c009": NewCard("c009","뜨거운 감자",5,"attack",[75,20],"모든 적에게 70의 피해를 주고 20의 화상 피해와 1턴의 지속시간을 부여합니다.","all_enemies","fire",rarity="uncommon").to_json_data(),                    
            "c010": NewCard("c010","지연된 알람",2,"effect",[50,2],"대상의 체력을 100 치유시키고 50의 독 피해와 2턴의 지속시간을 부여합니다.",attribute="poison",rarity="uncommon",modifier=0.5).to_json_data(),
            "c011": NewCard("c011","수많은 과제",3,"skill",3,"카드를 3장 뽑습니다.","self",modifier=1/3).to_json_data(),
            "c012": NewCard("c012","만반의 준비",5,"defence",35,"방어도를 35 얻습니다.","self").to_json_data(),
            "c013": NewCard("c013","불장",2,"effect",[0,3],"대상에게 3턴의 화상 지속시간을 부여합니다.",rarity="uncommon",modifier=1/3,attribute="fire").to_json_data(),
            "c014": NewCard("c014","교수님과의 식사",10,"attack",300,"대상에게 300의 피해를 입힙니다. 대상이 교수라면, 대신 처치합니다.",rarity="legendary").to_json_data(),
            "c015": NewCard("c015","공강",3,"skill",1,"최대 마나를 1 얻습니다.","self",rarity="uncommon",modifier=1).to_json_data(),

            "c016": NewCard("c016","되새기기",2,"defence",6,"방어도를 6 얻으며, 무한히 강화할 수 있습니다.","self",rarity="uncommon",modifier=0.5).to_json_data(),
            "c017": NewCard("c017","과제 기한 임박",2,"attack",60,"60의 피해를 입힙니다. 내 최대 마나가 2 이하라면 3배의 피해를 입힙니다.",rarity="uncommon").to_json_data(),
            "c018": NewCard("c018","이해하기 힘든 밈",1,"effect",3,"약화를 3 부여합니다.",attribute="frail").to_json_data(),
            "c019": NewCard("c019","역할 분담",5,"heal",30,"체력을 30 회복합니다. 이 카드가 사라지고 '발표' 혹은 '자료 조사' 혹은 'ppt 제작' 혹은 '불성실한 팀원'을 얻습니다.","self",rarity="rare").to_json_data(),
            "c020": NewCard("c020","발표",2,"heal",30,"체력을 30 회복하며 모든 적에게 약화 2를 부여합니다.","all_enemies").to_json_data(),
            "c021": NewCard("c021","자료 조사",3,"attack",150,"150의 피해를 줍니다.").to_json_data(),
            "c022": NewCard("c022","ppt 제작",2,"skill",-20,"모든 적의 방어력을 -20으로 만듭니다.","all_enemies",modifier=0.5).to_json_data(),
            "c023": NewCard("c023","불성실한 팀원",0,"skill",3,"방어력이 3 감소하고 약화를 3 얻습니다.","self",attribute=['frail','vulnerable'],modifier=-0.33).to_json_data(),
            "c024": NewCard("c024","기사회생",5,"attack",[120,50],"120의 피해를 줍니다. 내 체력이 50 이하라면 2배의 피해를 줍니다.",rarity="rare",modifier=[0.25,0.2]).to_json_data(),
            "c025": NewCard("c025","담탐",1,"skill",5,"에너지를 5 얻습니다. 연기를 버린카드 더미에 2장 넣습니다.","self",rarity="rare",modifier=0.2).to_json_data(),
            "c026": NewCard("c026","연기",0,"skill",0,"이건 뭐죠? 연기인가요?","self",modifier=0).to_json_data(),
            "c027": NewCard("c027","독기품은 공부",3,"attack",20,"독 위력을 20부여하고 50의 피해를 줍니다.",attribute="poison").to_json_data(),
            "c028": NewCard("c028","열정",2,"heal",30,"모든 적에게 화상 지속시간을 2 부여하고 체력을 30 회복합니다.","all_enemies").to_json_data(),
            "c029": NewCard("c029","예습",4,"defence",20,"방어도를 20 얻습니다.","self",rarity="uncommon").to_json_data(),
            "c030": NewCard("c030","실습",5,"effect",8,"공격력을 8 얻고 방어력을 12 얻습니다.","self",attribute='strength',rarity="rare").to_json_data(),
        }     
        """
            
        """
        return card_infos

    def _save_cards_to_json(self, card_list: list):
        """
        초기 카드 데이터를 JSON 파일로 저장합니다.
        """
        sorted_card_list = sorted(card_list, key=lambda card_data: card_data['card_id'])
        with open(self.json_file_path, 'w', encoding='utf-8') as f:
            json.dump(sorted_card_list, f, ensure_ascii=False, indent=4)

    def get_card_by_id(self, card_id: str) -> 'NewCard':
        """
        ID를 사용하여 특정 Card 객체를 반환합니다.
        """
        return self.cards.get(card_id)

    def get_all_cards(self) -> list['NewCard']:
        """
        모든 Card 객체를 리스트로 반환합니다.
        """
        return list(self.cards.values())
