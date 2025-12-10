# battle/controller/battle_controller.py

from typing import List, Tuple, Optional

# Service & Model Imports
from battle.service import battle_service
from battle.model.player_model import Player
from battle.model.monster_model import Monster
from stage.model.shop_model import SHOP_ITEMS # 아이템 정보 가져오기

# External Modules (Try-except for safety, though integration is assumed)
try:
    from card.model.Deck_Template import DeckManager
    from card.service.Card_Service import CardService
    from stage.model.stage_player_model import StagePlayer
    from stage.service.stage_service import StageMonsterInfo
except ImportError:
    pass

class BattleController:
    """
    UI(View)와 Battle Logic(Service) 사이를 중재하는 컨트롤러입니다.
    UI에서 발생하는 이벤트(클릭 등)를 받아 Service 함수를 호출하고, 결과를 UI가 그리기 쉬운 형태로 저장합니다.
    """

    def __init__(self):
        print("[DEBUG] BattleController Created") # 생성 로그
        # 전투 상태 데이터
        self.player: Optional[Player] = None
        self.monsters: List[Monster] = []
        self.deck_manager: Optional[DeckManager] = None
        self.card_service: Optional[CardService] = None
        self.inventory: dict = {} # 인벤토리 추가
        
        # 로그 및 상태
        self.logs: List[str] = []

        # 아이템 사용 팝업 상태
        self.item_confirmation_pending = False
        self.selected_item_info = None  # {'key': 'hp_potion', 'index': 0, 'name': '...', 'desc': '...'}

        # 흔들림 → 깜빡임
        self.monster_flash_effect = {}
        # 몬스터 공격 애니메이션 상태
        # 구조: { 'active': bool, 'timer': int, 'duration': int, 'indices': [int,...] }
        # duration은 프레임 단위(기본 6프레임 = 약 0.1초 at 60FPS)
        self.monster_attack_anim = { 'active': False, 'timer': 0, 'duration': 6, 'indices': [] }
        # 화면 흔들기 상태 (UI에서 참조)
        # 구조: {'active': bool, 'timer': int, 'duration': int, 'magnitude': int}
        self.screen_shake = {'active': False, 'timer': 0, 'duration': 0, 'magnitude': 0}


    def reset(self):
        """컨트롤러 상태를 초기화합니다."""
        self.player = None
        self.monsters = []
        self.deck_manager = None
        self.card_service = None
        self.inventory = {}
        self.logs = []
        self.battle_status = "WAITING"
        
        self.item_confirmation_pending = False
        self.selected_item_info = None

        print("[DEBUG] BattleController Reset")

    def start_item_confirmation(self, item_index: int):
        """
        [UI 호출] 아이템 클릭 시 호출. 사용 확인 팝업을 띄우기 위한 상태 설정.
        """
        item_keys = list(self.inventory.keys())
        if 0 <= item_index < len(item_keys):
            key = item_keys[item_index]
            item_def = SHOP_ITEMS.get(key, {})
            
            self.item_confirmation_pending = True
            self.selected_item_info = {
                'key': key,
                'index': item_index, # 인벤토리 내 순서 (나중에 실제 사용 시 재확인 필요)
                'name': item_def.get('name', key),
                'description': item_def.get('description', '효과 없음')
            }
            print(f"[CTRL] Item confirmation started: {key}")
        else:
            self.add_log("잘못된 아이템 선택입니다.")

    def confirm_item_use(self):
        """
        [UI 호출] 아이템 사용 '확인' 버튼 클릭 시 호출. 실제 사용 로직 수행.
        """
        if not self.item_confirmation_pending or not self.selected_item_info:
            return

        key = self.selected_item_info['key']
        
        # 실제 사용 로직 (Service)
        success, msg = battle_service.use_item(self.player, self.inventory, key)
        self.add_log(f"[아이템] {msg}")
        
        # 상태 초기화
        self.item_confirmation_pending = False
        self.selected_item_info = None

    def cancel_item_confirmation(self):
        """
        [UI 호출] 아이템 사용 '취소' 버튼 클릭 시 호출.
        """
        self.item_confirmation_pending = False
        self.selected_item_info = None
        self.add_log("아이템 사용을 취소했습니다.")

    def start_new_battle(self, stage_player: 'StagePlayer', monster_infos: List['StageMonsterInfo'], deck_manager: 'DeckManager' = None):
        """
        [UI 호출] 새로운 전투를 시작합니다.
        deck_manager: StageController에서 관리하는 덱 매니저 (강화 정보 유지용)
        """
        self.logs.append(">>> 전투 시스템 초기화 중...")
        
        # 인벤토리 연동
        self.inventory = getattr(stage_player, 'inventory', {})

        # 몬스터 정보 디버깅
        if monster_infos:
            print(f"[DEBUG] start_new_battle vs {monster_infos[0].name} (HP: {monster_infos[0].hp})")
        else:
            print("[DEBUG] start_new_battle called with NO MONSTERS")

        # Summon 기본값 설정
        self.selected_summon_key = "STUDENT_A"

        # Service를 통해 전투 객체 생성 및 초기화
        self.player, self.monsters, self.deck_manager, self.card_service, start_logs = \
            battle_service.start_battle(stage_player, monster_infos, deck_manager, selected_summon_key=self.selected_summon_key)
        
        # ⭐ 스테이지 플레이어가 보유한 유물을 battle_controller 로 전달
        self.relics = list(stage_player.relics)
        self.logs.extend(start_logs)
        self.battle_status = "BATTLE_CONTINUE"
        print("[Controller] 전투 시작 완료")

    def on_card_click(self, hand_index: int, target_monster_index: int = 0):
        """
        [UI 호출] 손패에 있는 카드를 클릭(사용)했을 때 호출합니다.
        
        Args:
            hand_index (int): UI에서 클릭한 카드가 손패의 몇 번째(0부터 시작)인지.
            target_monster_index (int): 타겟 몬스터의 인덱스 (기본값 0).
        """
        if self.battle_status != "BATTLE_CONTINUE":
            self.logs.append("전투 중이 아닙니다.")
            return

        # 1. 손패 유효성 검사
        if not self.deck_manager or hand_index >= len(self.deck_manager.hand):
            self.logs.append("잘못된 카드 선택입니다.")
            return

        # 2. 카드 Instance ID 추출 (DeckManager의 hand는 ID 리스트임)
        card_instance_id = self.deck_manager.hand[hand_index]

        # 3. Service 호출 (플레이어 행동)
        # play_card 함수가 마나 체크, 타겟팅, 효과 적용, 덱 처리를 모두 수행하고 로그를 반환함
        action_logs = battle_service.play_card(
            self.player,
            self.monsters,
            self.deck_manager,
            self.card_service,
            card_instance_id,
            target_monster_index
        )
        self.logs.extend(action_logs)

        # 공격력이 있는 카드일 때만 몬스터 깜박임 효과 적용
        if 0 <= target_monster_index < len(self.monsters):
            card_details = self.card_service.get_card_details(card_instance_id)
            if card_details:
                base_card, _ = card_details
                # 공격 타입이고 파워가 0보다 크면 깜박임 효과 적용
                # power가 리스트일 수 있으므로 체크
                power = base_card.power
                has_power = False
                if isinstance(power, list):
                    has_power = any(p > 0 for p in power)
                else:
                    has_power = power > 0
                
                if base_card.card_type == "attack" and has_power:
                    self.monster_flash_effect[target_monster_index] = 6   # 6프레임 깜빡임

        # 4. 전투 종료 여부 확인
        self._check_and_update_status()

    def on_end_turn_click(self):
        """
        [UI 호출] 턴 종료 버튼을 클릭했을 때 호출합니다.
        """
        print(f"[CTRL DEBUG] on_end_turn_click called. Status: {self.battle_status}") # 상태 확인 로그

        if self.battle_status != "BATTLE_CONTINUE":
            return

        self.logs.append(">>> 턴 종료 요청")

        # 미리 어떤 몬스터가 공격을 할지 인덱스를 수집합니다 (action 타입이 'attack')
        attack_indices = []
        for idx, m in enumerate(self.monsters):
            if not m.is_dead() and getattr(m, 'current_action', None):
                if m.current_action.get('type') == 'attack':
                    attack_indices.append(idx)

        # Service 호출 (턴 종료 및 몬스터 행동 처리)
        end_logs = battle_service.end_player_turn(
            self.player,
            self.monsters,
            self.deck_manager,
            self.selected_summon_key
        )
        self.logs.extend(end_logs)

        # 몬스터 공격 애니메이션 트리거
        if attack_indices:
            self.monster_attack_anim['active'] = True
            self.monster_attack_anim['timer'] = 0
            # duration(frames) 기본값 사용
            self.monster_attack_anim['indices'] = attack_indices

            # 화면 흔들기 트리거: 공격 몬스터 숫자에 비례
            # 매우 짧은 흔들기: 약 0.5초(30프레임)
            dur = 30  # 0.5초 가정(60FPS)
            mag = 2 + len(attack_indices) * 0.2
            self.screen_shake['active'] = True
            self.screen_shake['timer'] = 0
            self.screen_shake['duration'] = dur
            self.screen_shake['magnitude'] = mag

        # 전투 종료 여부 확인
        self._check_and_update_status()

    def _check_and_update_status(self):
        """내부적으로 전투 승패 상태를 갱신합니다."""
        result = battle_service.check_battle_status(self.player, self.monsters)
        self.battle_status = result.status
        
        if self.battle_status == "BATTLE_WIN":
            self.logs.append("🏆 승리! 전투가 종료되었습니다.")
        elif self.battle_status == "BATTLE_LOSE":
            self.logs.append("💀 패배... 눈앞이 깜깜해집니다.")

    # --- [View를 위한 Getter 함수들] ---
    # UI는 아래 함수들을 통해 화면에 필요한 정보를 가져갑니다.

    def get_player_info(self) -> dict:
        """플레이어의 현재 체력, 마나, 방어도 등을 반환"""
        if not self.player: return {}
        return {
            "hp": self.player.hp,
            "max_hp": self.player.max_hp,
            "mp": self.player.mp,
            "max_mp": self.player.max_mp,
            "block": self.player.block,
            "attack_power": self.player.attack_power
        }

    def get_monsters_info(self) -> List[dict]:
        """모든 몬스터의 상태 정보 리스트를 반환"""
        info_list = []
        for m in self.monsters:
            info = {
                "name": m.name,
                "hp": m.hp,
                "max_hp": m.max_hp,
                "block": m.block,
                "attack_power": m.attack_power, # 공격력 추가
                "is_dead": m.is_dead(),
                "pending_death": getattr(m, 'pending_death', False),
                "intent": str(m.current_action) if not m.is_dead() else "DEAD"
            }
            info_list.append(info)
        return info_list

    def get_hand_cards_info(self) -> List[dict]:
        """
        현재 손패에 있는 카드들의 정보를 UI 표시용으로 반환
        Return: [{'name': '타격', 'cost': 1, 'desc': '...', 'image': 'path'}, ...] 
        """
        if not self.deck_manager: return []
        
        # DeckManager의 get_hand_cards()는 (inst_id, card_obj, data) 튜플 리스트를 반환 (수정된 버전 기준)
        hand_data = self.deck_manager.get_hand_cards()
        
        ui_hand_list = []
        
        for item in hand_data:
            # 튜플 언패킹 (Deck_Template 버전에 따라 유연하게 처리)
            if len(item) == 3:
                inst_id, card_obj, inst_data = item
            else:
                continue 

            # Power 계산 (리스트인 경우 처리)
            raw_power = card_obj.power
            modifier = inst_data.get('modifier', 1.0)
            
            if isinstance(raw_power, list):
                # 리스트인 경우 각 요소에 modifier 곱하기
                final_power = [int(p * modifier) for p in raw_power]
            else:
                # 숫자인 경우
                final_power = int(raw_power * modifier)

            ui_hand_list.append({
                "name": card_obj.name,
                "cost": card_obj.cost,
                "power": final_power,
                "description": card_obj.description,
                "image_path": getattr(card_obj, 'image_path', None),
                "card_type": card_obj.card_type,
                "rarity": getattr(card_obj, 'rarity', 'common'),
                "target": getattr(card_obj, 'target', 'single_enemy'),
                "upgrade_level": inst_data.get('upgrade_level', 0) # 강화 레벨 추가
            })
        return ui_hand_list

    def get_recent_logs(self, count: int = 5) -> List[str]:
        """최근 로그 n개를 반환"""
        return self.logs[-count:]

    def get_inventory(self) -> dict:
        """플레이어의 인벤토리 정보를 반환"""
        return self.inventory

    def add_log(self, message: str):
        """외부에서 로그를 추가할 때 사용"""
        self.logs.append(message)