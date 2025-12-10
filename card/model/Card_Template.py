from typing import Optional

class NewCard:
    
    def __init__(self,card_id: str,name: str,cost: int,
                 card_type: str,power: int,description: str,
                 target: str= "single_enemy",attribute: str= "normal",rarity: str= "common",
                 image_path: Optional[str]= None, modifier: float = 0.25):
        """
        예시) NewCard(
        "c001",
        "벼락치기",
        1,
        "attack" ("attack" / "defence" / "heal" / "skill" / "effect"),
        6,
        "설명",
        "enemy" ("self" / "single_enemy" / "card" / "all_enemies"),
        "thunder" ("thunder" / "fire" / "ice" / "poison" / "normal"),
        "common" ("common" / "uncommon" / "rare" / "legendary")),
        "c002",
        None(안적어도됨)
        """
        self.card_id = card_id
        self.name = name
        self.cost = cost
        self.card_type = card_type
        self.power = power
        self.description = description
        self.target = target
        self.attribute = attribute
        self.rarity = rarity
        self.image_path = image_path
        if self.image_path == None:
            self.image_path = f"card/data/cards/card_image/{card_id}.png"
        self.modifier = modifier


      
    
    
    def to_json_data(self) -> dict:
        """
        이 카드 객체를 JSON 파일 저장에 적합한 딕셔너리 형태로 변환합니다.
        """
        
        return {
            "card_id": self.card_id,
            "name": self.name,
            "cost": self.cost,
            "card_type": self.card_type,
            "power": self.power,
            "description": self.description,
            "target": self.target ,
            "attribute": self.attribute,
            "rarity": self.rarity,
            "image_path": self.image_path,
            "modifier": self.modifier
        }
        
    def __str__(self):
        return f"[{self.name}] - 마나: {self.cost} , 타입: {self.card_type},{self.attribute}, 효과: {self.description}, 희귀도: {self.rarity}"