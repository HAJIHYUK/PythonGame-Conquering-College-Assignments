# stage/controller/stage_controller.py

"""
================================================================================
[UI 팀 친구를 위한 StageController 사용 설명서]

이 컨트롤러는 '게임 전체 진행(라운드 이동, 상점, 이벤트)'을 담당하는 리모컨이야!
메인 화면이나 상점 화면, 이벤트 화면에서 이 버튼들을 눌러주면 돼.

1. [게임 시작] '게임 시작' 버튼 누를 때
   ------------------------------------------------------------
   self.stage_controller = StageController()
   self.stage_controller.start_game()
   # -> 이러면 플레이어랑 덱이랑 다 만들어짐!


2. [라운드 정보] "지금 몬스터 누구야?", "배경 뭐 깔아야 해?"
   ------------------------------------------------------------
   info = self.stage_controller.get_current_round_info()
   # info['round_no'] : 현재 라운드 숫자 (1, 2, 3...)
   # info['round_type'] : 'normal'(전투), 'boss', 'shop', 'rest' 등
   # info['monster_info'] : 몬스터 정보 (이거 BattleController한테 넘겨주면 됨!)
   # info['background'] : 배경 이미지 파일 이름 ('bg_classroom.png' 등)


3. [전투 끝났을 때] BattleController가 "이겼어!"라고 하면
   ------------------------------------------------------------
   # 승리했으면 True 넣어서 호출해줘. (보상 주고 다음 라운드로 넘어감)
   self.stage_controller.finish_battle(is_win=True)

   # 그리고 전투를 이기고 나서, 스테이지 이벤트(악마/함정/휴식/룰렛)가
   # 나왔는지 확인하고 싶으면:
   event_info = self.stage_controller.roll_stage_event()
   # event_info 예시:
   #   {"has_event": False}
   #   {"has_event": True, "event_type": "devil", "message": "악마를 만났습니다"}


4. [이벤트가 떴을 때] (20% 확률, 악마/함정/휴식/룰렛 중 하나)
   ------------------------------------------------------------
   event_info = self.stage_controller.get_current_event()
   # event_info["event_type"] : "devil" / "trap" / "rest" / "roulette"
   # event_info["message"]    : UI에 띄울 문구
   #
   # 각 이벤트가 떴을 때 선택지는 아래처럼 StageController에 이미 함수가 있음.

   [악마 이벤트] - "악마를 만났습니다"
   ------------------------------------------------------------
   # 조건: 스테이지 클리어 후 20% 안에 들고, 그 중에서 악마가 선택됨.
   # 효과: 체력 50을 대가로 아래 둘 중 하나만 선택 가능
   #   1) 카드 1장 교체권 획득
   #   2) 공격력 +10

   # 1) 카드 1장 교체 선택
   msg = self.stage_controller.resolve_devil_event(choice="card")
   # 2) 공격력 +10 선택
   msg = self.stage_controller.resolve_devil_event(choice="attack")

   # 실제 "카드 교체"는 별도의 카드 보상 화면 / 덱 편집 로직에서 처리하고
   # 여기서는 "체력 50 지불" 까지만 책임진다고 보면 됨.


   [함정 이벤트] - "함정에 빠졌습니다"
   ------------------------------------------------------------
   # 조건: 스테이지 클리어 후 20% 안에 들고, 그 중에서 함정이 선택됨.
   # 효과: 플레이어가 둘 중 하나를 선택 (너가 원래 만든 규칙)
   #   1) 체력 50 즉시 감소
   #   2) 덱에서 무작위 카드 2장 제거

   # 1) 체력 선택
   msg = self.stage_controller.resolve_trap_event(choice="hp")
   # 2) 카드 2장 선택
   msg = self.stage_controller.resolve_trap_event(choice="cards")


   [휴식 이벤트] - "쉬는시간 이벤트"
   ------------------------------------------------------------
   # 조건: 스테이지 클리어 후 20% 안에 들고, 그 중에서 휴식이 선택됨.
   # 효과: 아래 세 가지 중 하나만 선택
   #   1) 체력 50 회복
   #   2) 카드 1장 교체권 (선택만 여기서, 실제 교체는 다른 로직에서)
   #   3) 공격력 +10

   msg = self.stage_controller.resolve_rest_event(choice="heal")       # 체력 50 회복
   msg = self.stage_controller.resolve_rest_event(choice="card")       # 카드 교체권 (체력 페널티 없음)
   msg = self.stage_controller.resolve_rest_event(choice="attack")     # 공격력 +10


   [룰렛 이벤트] - "룰렛 등장"
   ------------------------------------------------------------
   # 조건: 스테이지 클리어 후 20% 안에 들고, 그 중에서 룰렛이 선택됨.
   # 효과: 랜덤 버프/디버프 (간단 버전만 StageController에서 처리)
   #       - 체력 +30
   #       - 체력 -20
   #       - 골드 +50
   #       - 골드 -30
   msg = self.stage_controller.resolve_roulette_event()
   # msg 문자열을 그대로 UI에 보여주면 됨.


5. [상점 이용] 상점 화면에서 유저가 버튼 누르면
   ------------------------------------------------------------
   # Q. 포션 구매 버튼 누름
   msg = self.stage_controller.buy_potion()
   print(msg)

   # Q. 카드 제거 버튼 누름 (card_instance_id는 카드 목록에서 가져와야 함)
   self.stage_controller.remove_card(card_id)

   # Q. 카드 강화 버튼 누름
   self.stage_controller.upgrade_card(card_id)


6. [정보 보여주기] 화면에 유저 정보 띄울 때
   ------------------------------------------------------------
   # 플레이어 돈, 체력 등
   p = self.stage_controller.get_player_status()
   # p['gold'], p['hp'], p['max_hp'], p['relics'] (유물 리스트), p['inventory'] 등

   # 덱 목록 (상점/함정/이벤트에서 카드 정보 보여줄 때)
   deck = self.stage_controller.get_deck_list()
   # for card in deck: card['name'], card['power'], card['upgrade_level'],
   #                  card['modifier'], card['instance_id'], card['cost']


7. [아이템 사용] 인벤토리(아이템창)에서 아이템 쓸 때
   ------------------------------------------------------------
   # hp 포션 사용
   msg = self.stage_controller.use_item("hp_potion")
   print(msg)

   # 공격력 버프 아이템(있다면)
   msg = self.stage_controller.use_item("attack_buff")
================================================================================
"""

from typing import Optional, List, Dict, Tuple
import random
import traceback # 추가

# 필요한 모듈 임포트
try:
    from stage.service.stage_service import StageManager, StageMonsterInfo
    from stage.model.stage_player_model import StagePlayer
    from card.model.Deck_Template import DeckManager
    from card.data.Card_Loading import CardManager
except ImportError:
    # 테스트 환경 등에서 임포트가 안 될 때를 대비
    StageManager = None
    StageMonsterInfo = None
    StagePlayer = None
    DeckManager = None
    CardManager = None


class StageController:
    def __init__(self):
        # 핵심 매니저들
        self.player: Optional[StagePlayer] = None
        self.stage_manager: Optional[StageManager] = None
        self.deck_manager: Optional[DeckManager] = None

        # 상점 가격 설정
        self.PRICE_POTION = 30
        self.PRICE_REMOVE = 50
        self.PRICE_UPGRADE = 50

        # 스테이지 이벤트 관련 설정
        self.EVENT_PROBABILITY = 1.0  # 테스트용: 100% 확률로 이벤트 발생
        self.AVAILABLE_EVENTS = ["devil", "trap", "rest", "roulette"]

        # 현재 발생한 이벤트 정보 (없으면 None)
        self.current_event_type: Optional[str] = None
        self.current_event_message: Optional[str] = None

        # 함정 설정 (네가 직접 말한 값)
        self.TRAP_HP_DAMAGE = 50
        self.TRAP_CARD_LOSS_COUNT = 2

        # Summon 기본값 설정(STUDENT_A)
        self.selected_summon_key: Optional[str] = "STUDENT_A"

    # =========================================================================
    # [게임 시작 / 초기 세팅]
    # =========================================================================
    def start_game(self):
        """게임을 처음 시작할 때 호출합니다."""
        if StagePlayer is None or StageManager is None:
            print("[Stage] Stage 관련 모듈이 로드되지 않았습니다.")
            return

        # 1. 플레이어 생성
        self.player = StagePlayer(attack_power=0, base_max_mp=10)
        self.player.hp = 100
        self.player.max_hp = 100
        self.player.gold = 500  # 초기 자금 (테스트용 500)

        # 인벤토리 기본값 세팅 (아이템창용)
        if not hasattr(self.player, "inventory") or self.player.inventory is None:
            self.player.inventory = {
                "hp_potion": 0  # 기본 포션 0개
            }

        # 2. 매니저 초기화
        self.stage_manager = StageManager(self.player)

        # 3. 덱 매니저 초기화 (Card 모듈 연동)
        if CardManager is not None and DeckManager is not None:
            card_manager = CardManager()
            self.deck_manager = DeckManager(card_manager=card_manager)
            # 플레이어 덱과 동기화 (초기 덱은 StagePlayer __post_init__에서 생성됨)
            if getattr(self.player, "deck", None):
                pass 
        
        print("[Stage] 게임이 시작되었습니다.")

    def select_summon(self, summon_key: str):
        """UI에서 선택된 보조 캐릭터 키를 저장합니다."""
        if summon_key in ("STUDENT_A", "STUDENT_B", "STUDENT_C"):
            self.selected_summon_key = summon_key
            print(f"[StageController] 보조 캐릭터: {summon_key}로 설정됨.")
            return True
        return False

    def get_current_round_info(self) -> dict:
        """현재 라운드의 정보를 반환합니다."""
        if not self.stage_manager: return {}
        
        # StageManager에서 인카운터(몬스터 정보 묶음) 조회
        encounter = self.stage_manager.create_encounter_for_current_round()
        
        # 몬스터 정보는 인카운터에서 첫 번째 몬스터 (배틀 컨트롤러가 리스트를 받으므로 여기서 단일 객체로 넘김)
        monster_info = encounter.monsters[0] if encounter.monsters else None
        
        return {
            "round_no": self.stage_manager.current_round,
            "round_type": self.stage_manager.get_round_type(), # 이전에 get_round_type()을 사용했음
            "monster_info": monster_info, # BattleController에 넘겨줄 객체
            "background": encounter.background
        }

    def finish_battle(self, is_win: bool) -> dict:
        """전투가 끝났을 때 호출합니다. 획득한 보상 정보를 반환합니다."""
        # 현재 클리어한 라운드 번호를 기록해 둡니다. (finish_round() 호출로 값이 변경될 수 있음)
        rno_cleared = self.stage_manager.current_round if self.stage_manager else None
        print(f"[DEBUG] finish_battle called! (Round {rno_cleared})")
        # traceback.print_stack() # 로그 너무 길어서 주석 처리

        rewards = {'gold': 0, 'cards': [], 'items': [], 'relics': []}

        if not is_win:
            print("[Stage] 게임 오버...")
            return rewards

        # 1. 보상 지급 (골드)
        encounter = self.stage_manager.create_encounter_for_current_round()
        if encounter.monsters:
            base_reward = self.stage_manager.reward_for_monster_kill(encounter.monsters[0])
            gold_gain = base_reward.get('gold', 0)
            rewards['gold'] = gold_gain
            
            if self.player:
                self.player.gold += gold_gain
                
                # 2. 카드 보상 (랜덤 1장)
                if base_reward.get('add_card'):
                    random_id = f"c{random.randint(1, 30):03d}"
                    if self.deck_manager:
                        self.deck_manager.append_cards([random_id])
                        self.player.deck.append(random_id)
                    rewards['cards'].append(random_id)
                    print(f"[Stage] 보상 카드 획득: {random_id}")

                # 3. 포션 보상 (100% 확률 - 테스트용)
                if True:
                    potion_list = ["hp_potion", "strength_potion", "shield_potion"]
                    drop_item = random.choice(potion_list)
                    self.player.add_item(drop_item, 1)
                    rewards['items'].append(drop_item)
                    print(f"[Stage] 아이템 획득: {drop_item}")

                # 4. 유물 보상 (100% 확률 - 테스트용)
                relic_pool = ["student_id", "diploma", "first_prize_coupon", "exam_archive", "free_meal_pass"]
                # 이미 가진 것 제외 (중복 방지)
                available_relics = [r for r in relic_pool if r not in self.player.relics]
                
                if available_relics:
                    drop_relic = random.choice(available_relics)
                    self.player.add_relic(drop_relic)
                    rewards['relics'].append(drop_relic)
                    print(f"[Stage] 유물 획득: {drop_relic}")
        
        # 5. 라운드 종료 처리
        self.stage_manager.finish_round()
        print(f"[Stage] {self.stage_manager.current_round} 라운드로 진입합니다.")

        # 클리어한 라운드 정보(타입 등)를 보상 딕셔너리에 포함시켜 호출부가 판단하도록 함
        try:
            cleared_type = self.stage_manager.get_round_type(rno_cleared)
        except Exception:
            cleared_type = None
        rewards['cleared_round_no'] = rno_cleared
        rewards['cleared_round_type'] = cleared_type
        rewards['is_final_clear'] = (str(cleared_type).upper() == "FINAL_BOSS")

        return rewards

    # =========================================================================
    # [스테이지 이벤트 발생 판정]
    # =========================================================================
    def roll_stage_event(self) -> dict:
        """
        스테이지를 클리어한 뒤에 호출해서
        20% 확률로 악마/함정/휴식/룰렛 이벤트를 결정합니다.
        """
        # 기본값 초기화
        self.current_event_type = None
        self.current_event_message = None

        # 확률 체크 (현재 100%로 설정됨)
        if random.random() >= self.EVENT_PROBABILITY:
            return {"has_event": False}

        # 이벤트 종류 랜덤 선택
        event_type = random.choice(self.AVAILABLE_EVENTS)

        message_map = {
            "devil": "악마를 만났습니다",
            "trap": "함정에 빠졌습니다",
            "rest": "쉬는시간 이벤트",
            "roulette": "룰렛 등장",
        }
        message = message_map.get(event_type, "")

        self.current_event_type = event_type
        self.current_event_message = message

        return {
            "has_event": True,
            "event_type": event_type,
            "message": message,
        }

    def get_current_event(self) -> dict:
        if not self.current_event_type:
            return {"has_event": False}

        return {
            "has_event": True,
            "event_type": self.current_event_type,
            "message": self.current_event_message,
        }

    # =========================================================================
    # [악마 이벤트 처리]
    # =========================================================================
    def resolve_devil_event(self, choice: str) -> str:
        if not self.player: return "플레이어가 없습니다."

        if self.player.hp <= 50:
            return "체력이 부족해서 악마와 거래할 수 없습니다."

        # 체력 50 지불
        self.player.hp = max(0, self.player.hp - 50)

        if choice == "card":
            return "체력 50을 지불하고 카드 1장 교체 기회를 얻었습니다."
        elif choice == "attack":
            before = getattr(self.player, "attack_power", 0)
            self.player.attack_power = before + 10
            return "체력 50을 지불하고 공격력이 10 증가했습니다."
        else:
            return "알 수 없는 선택지입니다."

    # =========================================================================
    # [함정 이벤트 처리]
    # =========================================================================
    def resolve_trap_event(self, choice: str) -> str:
        if not self.player: return "플레이어가 없습니다."

        if choice == "hp":
            before = self.player.hp
            self.player.hp = max(0, self.player.hp - self.TRAP_HP_DAMAGE)
            real_damage = before - self.player.hp
            return f"함정 발동! 체력이 {real_damage} 감소했습니다."

        elif choice == "cards":
            if not self.deck_manager: return "덱 정보가 없어 카드를 가져갈 수 없습니다."

            cards = self.deck_manager.get_all_master_card_instances()
            if not cards: return "보유한 카드가 없어 함정이 발동되지 않았습니다."

            instance_ids = [inst_id for inst_id, _, _ in cards]
            remove_count = min(self.TRAP_CARD_LOSS_COUNT, len(instance_ids))
            to_remove = random.sample(instance_ids, remove_count)

            removed_ids = self.deck_manager.remove_cards(to_remove)
            if removed_ids:
                return f"함정 발동! 무작위 카드 {len(removed_ids)}장이 사라졌습니다."
            else:
                return "함정이 발동하려 했지만 카드를 가져가지 못했습니다."
        else:
            return "알 수 없는 선택지입니다."

    # =========================================================================
    # [휴식 이벤트 처리]
    # =========================================================================
    def resolve_rest_event(self, choice: str) -> str:
        if not self.player: return "플레이어가 없습니다."

        if choice == "heal":
            before = self.player.hp
            self.player.hp = min(self.player.max_hp, self.player.hp + 50)
            real_heal = self.player.hp - before
            if real_heal > 0:
                return f"휴식 이벤트! 체력을 {real_heal} 회복했습니다."
            else:
                return "휴식 이벤트! 체력이 이미 가득 찼습니다."
        elif choice == "card":
            # 바로 교체하지 않고, 카드를 선택하도록 신호를 보냄
            return "SELECT_CARD_TO_SWAP"
        elif choice == "attack":
            before = getattr(self.player, "attack_power", 0)
            self.player.attack_power = before + 10
            return "휴식 이벤트! 공격력이 10 증가했습니다."
        else:
            return "알 수 없는 선택지입니다."

    def swap_card_randomly(self, card_instance_id: int) -> str:
        """
        지정된 카드를 제거하고, 랜덤한 새 카드로 교체합니다.
        """
        if not self.deck_manager:
            return "덱 정보가 없습니다."

        # 1. 제거할 카드 이름 가져오기 (제거 전)
        card_instances = self.deck_manager.card_instances
        if card_instance_id not in card_instances:
            return "해당 카드를 찾을 수 없습니다."
        
        old_name = card_instances[card_instance_id].get('name', 'Unknown')

        # 2. 카드 제거
        self.deck_manager.remove_cards([card_instance_id])

        # 3. 새 카드 추가
        new_card_id = f"c{random.randint(1, 30):03d}"
        self.deck_manager.append_cards([new_card_id])
        
        # 플레이어 덱 리스트 동기화
        self.player.deck.append(new_card_id)

        # 4. 새 카드 이름 가져오기
        new_card_obj = self.deck_manager.card_manager.get_card_by_id(new_card_id)
        new_name = new_card_obj.name if new_card_obj else new_card_id

        return f"카드를 교체했습니다: [{old_name}] -> [{new_name}]"

    # =========================================================================
    # [룰렛 이벤트 처리]
    # =========================================================================
    def resolve_roulette_event(self) -> str:
        if not self.player: return "플레이어가 없습니다."

        outcomes = [
            ("hp_plus", 30),
            ("hp_minus", 20),
            ("gold_plus", 50),
            ("gold_minus", 30),
        ]
        kind, value = random.choice(outcomes)

        if kind == "hp_plus":
            before = self.player.hp
            self.player.hp = min(self.player.max_hp, self.player.hp + value)
            real_heal = self.player.hp - before
            if real_heal > 0:
                return f"룰렛 결과!\n체력이 {real_heal} 회복되었습니다."
            else:
                return "룰렛 결과! 체력이 이미 가득 찼습니다."
        elif kind == "hp_minus":
            before = self.player.hp
            self.player.hp = max(0, self.player.hp - value)
            real_damage = before - self.player.hp
            return f"룰렛 결과!\n체력이 {real_damage} 감소했습니다."
        elif kind == "gold_plus":
            self.player.gold += value
            return f"룰렛 결과!\n골드를 {value} 얻었습니다."
        elif kind == "gold_minus":
            lost = min(self.player.gold, value)
            self.player.gold -= lost
            return f"룰렛 결과!\n골드를 {lost} 잃었습니다."
        else:
            return "룰렛 결과를 알 수 없습니다."

    # =========================================================================
    # [상점 기능]
    # =========================================================================
    def buy_potion(self) -> str:
        """상점에서 체력 포션을 구매합니다."""
        if not self.player: return "플레이어가 없습니다."
        if self.player.gold < self.PRICE_POTION: return "골드가 부족합니다."

        self.player.gold -= self.PRICE_POTION

        if not hasattr(self.player, "inventory") or self.player.inventory is None:
            self.player.inventory = {"hp_potion": 0}

        current = self.player.inventory.get("hp_potion", 0)
        self.player.inventory["hp_potion"] = current + 1

        # 체력 회복도 같이
        before = self.player.hp
        self.player.hp = min(self.player.max_hp, self.player.hp + 20)
        real_heal = self.player.hp - before
        
        msg = "포션을 구매하여 인벤토리에 추가했습니다."
        if real_heal > 0:
            msg += f" (체력 {real_heal} 회복)"
        else:
            msg += " (체력은 이미 가득 찼습니다)"
        return msg

    def remove_card(self, card_instance_id: int) -> str:
        if not self.player: return "플레이어가 없습니다."
        if self.player.gold < self.PRICE_REMOVE: return "골드가 부족합니다."

        if self.deck_manager:
            removed_ids = self.deck_manager.remove_cards([card_instance_id])
            if removed_ids:
                self.player.gold -= self.PRICE_REMOVE
                return "카드를 제거했습니다."

        return "카드 제거에 실패했습니다."

    def upgrade_card(self, card_instance_id: int) -> str:
        if not self.player: return "플레이어가 없습니다."
        if self.player.gold < self.PRICE_UPGRADE: return "골드가 부족합니다."

        if self.deck_manager:
            self.deck_manager.upgrade_card(card_instance_id)
            self.player.gold -= self.PRICE_UPGRADE
            return "카드가 강화되었습니다!"

        return "카드 강화에 실패했습니다."

    # =========================================================================
    # [아이템 사용 기능]
    # =========================================================================
    def use_item(self, item_key: str) -> Tuple[bool, str]:
        if not self.player: return (False, "플레이어가 없습니다.")

        if not hasattr(self.player, "inventory") or self.player.inventory is None:
            self.player.inventory = {}

        inventory: Dict[str, int] = self.player.inventory
        count = inventory.get(item_key, 0)
        if count <= 0:
            return (False, "해당 아이템이 없습니다.")

        msg = ""
        if item_key == "hp_potion":
            before = self.player.hp
            self.player.hp = min(self.player.max_hp, self.player.hp + 20)
            real_heal = self.player.hp - before
            if real_heal > 0:
                msg = f"포션을 사용하여 체력을 {real_heal} 회복했습니다."
            else:
                msg = "체력이 이미 가득 찼습니다."
        elif item_key == "strength_potion":
            msg = "힘 포션을 사용하여 공격력이 2 증가했습니다."
        elif item_key == "shield_potion":
            msg = "방어 포션을 사용했습니다."
        elif item_key == "attack_buff":
            before = getattr(self.player, "attack_power", 0)
            self.player.attack_power = before + 10
            msg = "아이템을 사용하여 공격력이 10 증가했습니다."
        else:
            return (False, "아직 구현되지 않은 아이템입니다.")

        inventory[item_key] = count - 1
        self.player.inventory = inventory

        return (True, msg)

    # =========================================================================
    # [정보 조회 - UI용]
    # =========================================================================
    def get_player_status(self) -> dict:
        if not self.player: return {}
        data = self.player.to_dict()
        if "inventory" not in data:
            if hasattr(self.player, "inventory") and self.player.inventory is not None:
                data["inventory"] = self.player.inventory
            else:
                data["inventory"] = {}
        return data

    def get_deck_list(self) -> List[dict]:
        if not self.deck_manager: return []
        cards = self.deck_manager.get_all_master_card_instances()
        result: List[dict] = []
        for inst_id, card_obj, data in cards:
            result.append({
                "instance_id": inst_id,
                "name": card_obj.name,
                "power": card_obj.power,
                "upgrade_level": data.get("upgrade_level", 0),
                "modifier": data.get("modifier", 1.0),
                "cost": card_obj.cost,
            })
        return result
