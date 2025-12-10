import pygame
import sys

# -----------------------------
# 화면 상태 관리
# -----------------------------
from ui.core.screen_manager import get_screen, set_screen

# -----------------------------
# 화면별 View/Controller
# -----------------------------
from ui.screens.main_menu.view import init_main_menu, draw_main_menu
from ui.screens.main_menu.controller import handle_main_menu_click

from ui.screens.stage_select.view import init_stage_select, draw_stage_select
from ui.screens.stage_select.controller import handle_stage_select_click

from ui.screens.battle.view import init_battle_screen, draw_battle_screen
from ui.screens.battle.controller import handle_battle_ui_click

from ui.screens.shop.view import draw_shop_screen
from ui.screens.shop.controller import handle_shop_click

from ui.screens.event.view import draw_event_screen
from ui.screens.event.controller import handle_event_click

from ui.screens.victory.view import VictoryScreen
from ui.screens.defeat.view import DefeatScreen

from ui.screens.relic.view import draw_relic_screen
from ui.screens.relic.controller import handle_relic_click

from ui.screens.final_clear.view import FinalClearScreen
from ui.screens.final_clear.controller import handle_final_clear_click

from ui.screens.summon_select.view import init_summon_select_screen, draw_summon_select_screen
from ui.screens.summon_select.controller import handle_selection_click

# -----------------------------
# 백엔드 컨트롤러
# -----------------------------
from stage.controller.stage_controller import StageController
from battle.controller.battle_controller import BattleController

# ============================
# Pygame 초기화
# ============================
pygame.init()
pygame.mixer.init()

screen = pygame.display.set_mode((1280, 720))
pygame.display.set_caption("Python Team Project")

clock = pygame.time.Clock()
FPS = 60

# ============================
# 배경음악
# ============================
pygame.mixer.music.load("ui/assets/sounds/main_bgm.mp3")
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play(-1)

battle_bgm = pygame.mixer.Sound("ui/assets/sounds/battle_bgm.mp3")
battle_bgm.set_volume(0.6)

button_sound = pygame.mixer.Sound("ui/assets/sounds/button_click.mp3")
button_sound.set_volume(0.6)

# ============================
# 전역 컨트롤러
# ============================
stage_controller = None
battle_controller = None

victory_screen = None
defeat_screen = None
final_clear_screen = None

# 승리 중복 처리 방지 플래그
processed_win = False

# 상점 모드 상태
shop_mode = 'NORMAL'
shop_message = "" 
shop_card_preview = None  # NORMAL 모드에서 카드 클릭 시 상세보기용


# 이벤트 결과 메시지
event_result_message = None
# 전투 후 보상 임시 저장
pending_victory_rewards = None

# 전투 후 발생한 이벤트인지 여부 (라운드 중복 증가 방지용)
is_post_battle_event = False

# 초기화
init_main_menu(screen)
init_stage_select(screen)
init_summon_select_screen(screen)
set_screen("MAIN_MENU")

# UI Rect 변수들
shop_buttons = {}
event_buttons = {}
card_rects = []
end_turn_rect = None
draw_button = None
item_rects = None
monster_rects = []
relic_close_rect = None
summon_rects = None

# 타겟팅 상태
selected_card_index = None

while True:
    mouse_x, mouse_y = pygame.mouse.get_pos()

    # ---------------------------------------------------------
    # [1] 이벤트 처리
    # ---------------------------------------------------------
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.MOUSEBUTTONDOWN:
            if button_sound: button_sound.play()

            current_screen = get_screen()

            # 1. 메인 메뉴
            if current_screen == "MAIN_MENU":
                action = handle_main_menu_click(mouse_x, mouse_y)
                if action == "START":
                    stage_controller = StageController()
                    stage_controller.start_game()
                    set_screen("SUMMON_SELECT")
                    pygame.event.clear()
                    break
                elif action == "QUIT":
                    pygame.quit()
                    sys.exit()
            
            # 1.5! 소환수 선택
            elif current_screen == "SUMMON_SELECT":
                # ... (rects 정의 로직 유지) ...
                summon_rect_list, start_button = summon_rects

                result = handle_selection_click(mouse_x, mouse_y, summon_rect_list, start_button, stage_controller)
                
                if result:
                    action, value = result
                    
                    if action == "START_BATTLE":
                        # ⭐️ 수정: 선택 완료 후 STAGE_SELECT로 이동 ⭐️
                        
                        # UI 팀 친구에게 보조 캐릭터가 저장되었다는 메시지 출력 (선택적)
                        print(f"### DEBUG: 보조 캐릭터 선택 완료. Stage Select로 이동.") 
                        
                        set_screen("STAGE_SELECT") 
                        pygame.event.clear()
                        break
                    elif action == "SELECT":
                        # 캐릭터 선택 시 (하이라이트만 변경)
                        print(f"선택: {value} (StageController에 저장됨)")
                        pass

            # 2. 스테이지 선택
            elif get_screen() == "STAGE_SELECT":
                battle_controller = None 

                result = handle_stage_select_click(mouse_x, mouse_y, stage_controller)

                if result:
                    action_type, value = result
                    
                    if action_type == "GOTO_SHOP":
                        set_screen("SHOP")
                        pygame.event.clear()
                        break
                    
                    elif action_type == "SHOW_RELICS":
                        set_screen("RELIC")
                        pygame.event.clear()
                        break

                    elif action_type == "STAGE_SELECTED":
                        print(f"### DEBUG: Stage {value} selected! Starting battle...")
                        
                        if stage_controller is None:
                            print("ERROR: stage_controller is None (start_game()가 실행되지 않음)")
                            continue

                        round_info = stage_controller.get_current_round_info()
                        rtype = round_info.get("round_type", "NORMAL")

                        if rtype == "SHOP":
                            set_screen("SHOP")
                            pygame.event.clear()
                            break
                        elif rtype == "REST" or rtype == "EVENT":
                            stage_controller.roll_stage_event() 
                            is_post_battle_event = False # 스테이지 자체 이벤트임
                            set_screen("EVENT")
                            pygame.event.clear()
                            break
                        else:
                            encounter = stage_controller.stage_manager.create_encounter_for_current_round()
                            monster_infos = encounter.monsters 
                            player = stage_controller.player
                            deck_manager = stage_controller.deck_manager

                            battle_controller = BattleController()
                            battle_controller.start_new_battle(
                                stage_player=player,
                                monster_infos=monster_infos, 
                                deck_manager=deck_manager
                            )

                            current_stage = stage_controller.stage_manager.current_round

                            init_battle_screen(screen, battle_controller, current_stage)

                            
                            pygame.mixer.music.pause()
                            battle_bgm.stop()
                            battle_bgm.play(-1)
                            
                            set_screen("BATTLE")
                            processed_win = False
                            pygame.event.clear()
                            break

            # 3. 배틀 화면
            elif current_screen == "BATTLE":
                # 팝업이 열려있으면 클릭으로 닫기 (기존 단순 팝업 로직)
                from ui.screens.battle.view import popup_active, set_popup
                if popup_active:
                    set_popup(False)
                    continue
                
                # ⭐️ [수정] draw_battle_screen 반환값에 popup_buttons 추가됨
                # 하지만 여기는 이벤트 루프라 draw 호출 시점이 아님.
                # draw는 아래 [2] 화면 그리기 섹션에서 호출되고, 거기서 반환된 rect들을 전역변수에 저장해야 함.
                # 현재 main.py 구조상 draw_battle_screen은 아래에서 호출되고, rect들은 전역 변수로 저장되어 있음.
                # 따라서 여기서는 전역 변수 `popup_buttons`를 참조해야 함. (아래 초기화 코드 확인 필요)
                
                # popup_buttons가 정의되지 않았을 경우를 대비해 None 처리
                current_popup_btns = globals().get('popup_buttons', None)

                action = handle_battle_ui_click(
                    mouse_x, mouse_y, 
                    card_rects, end_turn_rect, draw_button, 
                    item_rects, monster_rects, relic_rects,
                    popup_buttons=current_popup_btns # ⭐️ 추가
                )
                
                if action:
                    mode, val = action

                    if mode == "POPUP_CONFIRM": # ⭐️ 추가
                        battle_controller.confirm_item_use()
                    
                    elif mode == "POPUP_CANCEL": # ⭐️ 추가
                        battle_controller.cancel_item_confirmation()

                    elif mode == "CARD": 
                        # 스마트 타겟팅: 카드의 타겟 속성 확인
                        hand_cards = battle_controller.get_hand_cards_info()
                        if 0 <= val < len(hand_cards):
                            card_info = hand_cards[val]
                            target_type = card_info.get('target', 'single_enemy') # 기본값은 단일 타겟

                            if target_type in ["single_enemy", "enemy"]:
                                # 타겟팅 필요 -> 선택 모드 진입
                                selected_card_index = val
                                print(f"카드 선택됨: {val}번 ({card_info['name']}). 대상을 선택하세요.")
                            else:
                                # 타겟팅 불필요 (self, all_enemies) -> 즉시 사용
                                print(f"즉시 사용 카드: {val}번 ({card_info['name']}) - {target_type}")
                                battle_controller.on_card_click(val)
                                selected_card_index = None # 혹시 남아있을 선택 해제
                        else:
                            print("잘못된 카드 인덱스입니다.")
                    
                    elif mode == "MONSTER":
                        if selected_card_index is not None:
                            print(f"몬스터 선택됨: {val}번. 공격!")
                            battle_controller.on_card_click(selected_card_index, val)
                            selected_card_index = None 
                        else:
                            print("카드를 먼저 선택하세요.")

                    elif mode == "END_TURN":
                        print(">>> END_TURN CLICKED")
                        battle_controller.on_end_turn_click()
                        selected_card_index = None
                    
                    elif mode == "DRAW":
                        if battle_controller.player and battle_controller.deck_manager:
                            current_hand_size = len(battle_controller.deck_manager.hand)
                            if current_hand_size >= 5:
                                battle_controller.add_log("손패가 가득 차서(5장) 카드를 뽑을 수 없습니다.")
                            elif battle_controller.player.hp > 5:
                                battle_controller.player.hp -= 5
                                battle_controller.deck_manager.draw_card(1)
                                battle_controller.add_log("체력 5를 소모하여 카드를 1장 뽑았습니다.")
                            else:
                                battle_controller.add_log("체력이 부족하여 카드를 뽑을 수 없습니다.")
                    
                    elif mode == "ITEM":
                        print(">>> ITEM CLICKED (Confirmation Start)")
                        # ⭐️ 수정: 바로 사용하지 않고 확인 팝업 띄우기
                        battle_controller.start_item_confirmation(val)

                    elif mode == "RELIC":
                        # 유물 클릭 시 팝업 표시
                        relics = getattr(battle_controller, "relics", [])
                        if 0 <= val < len(relics):
                            relic_key = relics[val]
                            from ui.screens.battle.view import set_popup
                            set_popup(True, "relic", relic_key)
                            print(f"[DEBUG] Relic popup opened: {relic_key}")
                
                if battle_controller and battle_controller.battle_status == "BATTLE_WIN":
                    if not processed_win:
                        battle_bgm.stop()
                        pygame.mixer.music.unpause()
                        
                        # ⭐️ [중요] 전투 종료 시 체력 동기화
                        if battle_controller.player:
                            print(f"[DEBUG] 전투 종료 HP 동기화: {stage_controller.player.hp} -> {battle_controller.player.hp}")
                            stage_controller.player.hp = battle_controller.player.hp

                        rewards = stage_controller.finish_battle(is_win=True)

                        if battle_controller:
                            battle_controller.reset()
                        battle_controller = None
                        processed_win = True

                        # 만약 방금 클리어한 라운드가 전체 라운드 수에 해당하면
                        # 이벤트 화면 대신 바로 최종 클리어 화면으로 이동하도록 처리
                        try:
                            cleared_no = rewards.get('cleared_round_no')
                            total = stage_controller.stage_manager.total_rounds if stage_controller and stage_controller.stage_manager else None
                        except Exception:
                            cleared_no = None
                            total = None

                        if cleared_no is not None and total is not None and int(cleared_no) >= int(total):
                            final_clear_screen = FinalClearScreen(screen)
                            set_screen("FINAL_CLEAR")
                            pygame.event.clear()
                            break

                        event_info = stage_controller.roll_stage_event()
                        if event_info['has_event']:
                            is_post_battle_event = True
                            pending_victory_rewards = rewards  # ⭐️ 이벤트 후 보상 표시를 위해 저장
                            set_screen("EVENT")
                            pygame.event.clear()
                            break
                        else:
                            victory_screen = VictoryScreen(screen, stage_controller, rewards)
                            set_screen("VICTORY")
                            pygame.event.clear()
                            break

                elif battle_controller and battle_controller.battle_status == "BATTLE_LOSE":
                    battle_bgm.stop()
                    pygame.mixer.music.unpause()
                    
                    if battle_controller:
                        battle_controller.reset()
                    battle_controller = None

                    defeat_screen = DefeatScreen(screen)
                    set_screen("DEFEAT")
                    pygame.event.clear()
                    break

            # 4. 상점 화면
            elif current_screen == "SHOP":
                action, value = handle_shop_click(mouse_x, mouse_y, shop_buttons)
                
                if action:
                    print(f"[DEBUG] Shop Action: {action}, Value: {value}")

                # 클릭이 없으면 미리보기 닫기
                if action is None:
                    shop_card_preview = None

                if action == "potion":
                    shop_card_preview = None
                    msg = stage_controller.buy_potion()
                    print(msg)
                    shop_message = msg
                elif action == "mode_remove":
                    shop_card_preview = None
                    shop_mode = 'SELECT_REMOVE'
                    shop_message = "제거할 카드를 선택하세요."
                elif action == "mode_upgrade":
                    shop_card_preview = None
                    shop_mode = 'SELECT_UPGRADE'
                    shop_message = "강화할 카드를 선택하세요."
                elif action == "cancel":
                    shop_card_preview = None
                    shop_mode = 'NORMAL'
                    shop_message = "취소되었습니다."
                elif action == "card_select":
                    # NORMAL 모드에서는 상세보기 토글
                    if shop_mode == 'NORMAL':
                        # 클릭한 카드가 이미 미리보기 중이면 닫고, 아니면 열기
                        if shop_card_preview == value:
                            shop_card_preview = None
                        else:
                            shop_card_preview = value
                    elif shop_mode == 'SELECT_REMOVE':
                        msg = stage_controller.remove_card(value)
                        print(msg)
                        shop_message = msg
                        shop_mode = 'NORMAL'
                    elif shop_mode == 'SELECT_UPGRADE':
                        msg = stage_controller.upgrade_card(value)
                        print(msg)
                        shop_message = msg
                        shop_mode = 'NORMAL'
                    elif shop_mode == 'SELECT_SWAP':
                        # 휴식 이벤트 카드 교체
                        msg = stage_controller.swap_card_randomly(value)
                        print(msg)
                        event_result_message = msg
                        shop_mode = 'NORMAL'
                        set_screen("EVENT")
                        pygame.event.clear()
                        break
                elif action == "exit":
                    shop_card_preview = None
                    shop_mode = 'NORMAL'
                    shop_message = ""
                    set_screen("STAGE_SELECT")
                    pygame.event.clear()
                    break

            # 5. 이벤트 화면
            elif get_screen() == "EVENT":
                action = handle_event_click(mouse_x, mouse_y, event_buttons)
                
                if event_result_message:
                    if action == 'confirm':
                        event_result_message = None
                        
                        # 전투 후 이벤트면 라운드 증가 안 함
                        if not is_post_battle_event:
                            stage_controller.stage_manager.finish_round()
                            set_screen("STAGE_SELECT")
                            pygame.event.clear()
                            break
                        else:
                            # ⭐️ 전투 후 이벤트였다면, 반드시 보상(VICTORY) 화면을 거쳐감
                            if pending_victory_rewards:
                                victory_screen = VictoryScreen(screen, stage_controller, pending_victory_rewards)
                                pending_victory_rewards = None
                                set_screen("VICTORY")
                                pygame.event.clear()
                                break
                            else:
                                set_screen("STAGE_SELECT")
                                pygame.event.clear()
                                break
                else:
                    if action:
                        msg = None
                        if action == 'devil_card': msg = stage_controller.resolve_devil_event("card")
                        elif action == 'devil_attack': msg = stage_controller.resolve_devil_event("attack")
                        elif action == 'rest_heal': msg = stage_controller.resolve_rest_event("heal")
                        
                        elif action == 'rest_card': 
                            # 휴식 - 카드 교체
                            msg = stage_controller.resolve_rest_event("card")
                            if msg == "SELECT_CARD_TO_SWAP":
                                shop_mode = 'SELECT_SWAP'
                                set_screen("SHOP") 
                                pygame.event.clear()
                                break
                        
                        elif action == 'rest_attack': msg = stage_controller.resolve_rest_event("attack")
                        elif action == 'roulette_spin': msg = stage_controller.resolve_roulette_event()
                        elif action == 'trap_hp': msg = stage_controller.resolve_trap_event("hp")
                        elif action == 'trap_card': msg = stage_controller.resolve_trap_event("cards")
                        elif action == 'continue':
                            if not is_post_battle_event:
                                stage_controller.stage_manager.finish_round()
                            set_screen("STAGE_SELECT")
                            pygame.event.clear()
                            break
                        
                        if msg:
                            event_result_message = msg

            # 6. 승리 화면
            elif current_screen == "VICTORY":
                code = victory_screen.handle_click((mouse_x, mouse_y))
                if code:
                    # 승리 화면에서 '마지막 클리어' 여부는 보상 객체의 cleared_round_no로 판단
                    try:
                        cleared_no = getattr(victory_screen, 'rewards', {}).get('cleared_round_no')
                        total = stage_controller.stage_manager.total_rounds if stage_controller and stage_controller.stage_manager else None
                    except Exception:
                        cleared_no = None
                        total = None

                    if cleared_no is not None and total is not None and int(cleared_no) >= int(total):
                        final_clear_screen = FinalClearScreen(screen)
                        set_screen("FINAL_CLEAR")
                        pygame.event.clear()
                        break
                    else:
                        set_screen("STAGE_SELECT")
                        pygame.event.clear()
                        break

            # 7. 패배 화면
            elif current_screen == "DEFEAT":
                set_screen("MAIN_MENU")
                pygame.event.clear()
                break

            # 8. 유물 화면
            elif current_screen == "RELIC":
                if relic_close_rect and relic_close_rect.collidepoint(mouse_x, mouse_y):
                    set_screen("STAGE_SELECT")
                    pygame.event.clear()
                    break

            # 9. 최종 클리어 화면 ⭐️ 추가 ⭐️
            elif current_screen == "FINAL_CLEAR":
                code = handle_final_clear_click((mouse_x, mouse_y))
                if code:  # 클릭 시 메인 메뉴로
                    set_screen("MAIN_MENU")
                    stage_controller = None
                    pygame.event.clear()
                    break

    # ---------------------------------------------------------
    # [2] 화면 그리기
    # ---------------------------------------------------------
    if get_screen() == "MAIN_MENU":
        draw_main_menu()
    elif get_screen() == "STAGE_SELECT":
        draw_stage_select(stage_controller)
    elif get_screen() == "SUMMON_SELECT": # ⭐️ SUMMON_SELECT 화면 그리기 추가 ⭐️
        current_select_key = stage_controller.selected_summon_key
        # draw_summon_select_screen은 rects를 반환해야 함
        summon_rects = draw_summon_select_screen(current_select_key)
    elif get_screen() == "BATTLE":
        # ⭐️ 수정: 반환값 개수 맞춤 (7개)
        card_rects, end_turn_rect, draw_button, item_rects, monster_rects, relic_rects, popup_buttons = draw_battle_screen(selected_card_index)
    elif get_screen() == "SHOP":
        shop_buttons = draw_shop_screen(screen, stage_controller, shop_mode, shop_message)
        # 상점에서 카드 미리보기 렌더
        if shop_card_preview is not None:
            deck = stage_controller.get_deck_list()
            target = None
            for c in deck:
                if c.get('instance_id') == shop_card_preview:
                    target = c
                    break
            if target:
                pv_w, pv_h = 420, 300
                pv_x, pv_y = 820, 140
                pv_rect = pygame.Rect(pv_x, pv_y, pv_w, pv_h)
                pygame.draw.rect(screen, (10, 10, 10), pv_rect, border_radius=10)
                pygame.draw.rect(screen, (200, 200, 200), pv_rect, 2, border_radius=10)

                title_font = pygame.font.SysFont('malgungothic', 26)
                title_s = title_font.render(target.get('name', 'Unknown'), True, (255,255,255))
                screen.blit(title_s, (pv_x + 16, pv_y + 12))

                try:
                    img_path = target.get('image_path')
                    if img_path:
                        img = pygame.image.load(img_path).convert_alpha()
                        img = pygame.transform.scale(img, (160, 160))
                        screen.blit(img, (pv_x + pv_w - 180, pv_y + 16))
                except Exception:
                    pass

                desc_font = pygame.font.SysFont('malgungothic', 18)
                desc = target.get('description', '')
                for i in range(0, min(len(desc), 240), 40):
                    ln = desc[i:i+40]
                    s = desc_font.render(ln, True, (220,220,220))
                    screen.blit(s, (pv_x + 16, pv_y + 56 + (i//40)*26))

                stat_font = pygame.font.SysFont('malgungothic', 18)
                stat1 = f"Power: {target.get('power')}"
                stat2 = f"Cost: {target.get('cost')}"
                screen.blit(stat_font.render(stat1, True, (200,200,200)), (pv_x + 16, pv_y + pv_h - 60))
                screen.blit(stat_font.render(stat2, True, (200,200,200)), (pv_x + 16, pv_y + pv_h - 34))
    elif get_screen() == "EVENT":
        event_buttons = draw_event_screen(screen, stage_controller, event_result_message)
    elif get_screen() == "VICTORY":
        victory_screen.draw()
    elif get_screen() == "DEFEAT":
        defeat_screen.draw()
    elif get_screen() == "FINAL_CLEAR":
        final_clear_screen.draw()
    elif get_screen() == "RELIC":
        relic_close_rect = draw_relic_screen(screen, stage_controller)

    pygame.display.update()
    clock.tick(FPS)