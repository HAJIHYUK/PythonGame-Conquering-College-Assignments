# 스테이지 <-> 카드 시스템 연결 브리지
# - attach_deck(manager): DeckManager 자동 탐색/초기화 + StagePlayer 덱 필드 채우기
# - award_card(manager, card_id): 카드 보상 지급(DeckManager/StagePlayer 양쪽 반영)

from typing import Any, List, Optional
import importlib
import inspect


# ─────────────────────────────────────────────────────────────
# 내부 유틸
def _ensure_player_deck_fields(manager: Any) -> None:
    player = getattr(manager, "player", None)
    if player is None:
        raise RuntimeError("StageManager에 player가 없습니다.")
    # StagePlayer.deck (card_id 문자열 리스트)
    if not hasattr(player, "deck") or player.deck is None:
        setattr(player, "deck", [])
    # StagePlayer.deck_instance_ids (인스턴스 ID 정수 리스트, 인스턴스형 DeckManager용)
    if not hasattr(player, "deck_instance_ids") or player.deck_instance_ids is None:
        setattr(player, "deck_instance_ids", [])


def _normalize_ids_from_strings(deck_like) -> List[str]:
    """['C001','C002',...] 형태 그대로 정규화"""
    if not deck_like:
        return []
    if isinstance(deck_like, list) and (not deck_like or isinstance(deck_like[0], str)):
        return [x for x in deck_like if isinstance(x, str) and x]
    return []


def _collect_from_instance_style(dm: Any) -> (List[str], List[int]):
    """
    인스턴스 기반 DeckManager 지원:
    - master_deck_ids: List[int] (인스턴스 ID)
    - card_instances: Dict[int, {'card_id': str, ...}]
    """
    inst_ids = list(getattr(dm, "master_deck_ids", [])) or list(getattr(dm, "deck", []))
    instances = getattr(dm, "card_instances", {})
    card_ids: List[str] = []
    out_inst: List[int] = []
    for iid in inst_ids:
        # iid 가 int 인 경우만 취급
        if isinstance(iid, int):
            data = instances.get(iid, {})
            cid = data.get("card_id")
            if isinstance(cid, str) and cid:
                card_ids.append(cid)
                out_inst.append(iid)
    return card_ids, out_inst


def _collect_from_string_style(dm: Any) -> List[str]:
    """
    문자열 card_id 기반 DeckManager 지원:
    - master_deck_ids: List[str] or deck: List[str]
    """
    # 우선 master_deck_ids
    ids = _normalize_ids_from_strings(getattr(dm, "master_deck_ids", []))
    if ids:
        return ids
    # 그 다음 deck
    ids = _normalize_ids_from_strings(getattr(dm, "deck", []))
    return ids


def _get_deck_ids(dm: Any) -> (List[str], List[int]):
    """
    deck 정보를 card_id 리스트, instance_id 리스트로 동시에 수집.
    - 문자열형 DM -> (card_ids, [])
    - 인스턴스형 DM -> (card_ids, instance_ids)
    """
    # 1) 문자열형 시도
    s = _collect_from_string_style(dm)
    if s:
        return s, []
    # 2) 인스턴스형 시도
    c, inst = _collect_from_instance_style(dm)
    return c, inst


# ─────────────────────────────────────────────────────────────
# DeckManager 자동 로드 (실패 시 None)
def _try_build_deck_manager() -> Optional[Any]:
    """
    가능한 모듈 경로를 순차 탐색:
    - 최신 템플릿/예전 템플릿/일반 경로 모두 대응
    """
    candidates = [
        "Deck_Template",          # 최신 템플릿 파일명일 수 있음
        "Deck_Template_old",      # 구버전 템플릿
        "cards.deck_manager",     # 표준 경로
        "card.deck_model",        # 템플릿 주석에 나온 경로
        "card.deck_manager",
        "card.Deck_Template",
    ]
    for modname in candidates:
        try:
            mod = importlib.import_module(modname)
        except Exception:
            continue

        # 클래스 찾기
        DeckManager = getattr(mod, "DeckManager", None)
        if not DeckManager:
            continue

        # 생성자 시그니처 확인
        try:
            sig = inspect.signature(DeckManager)
        except Exception:
            sig = None

        # CardManager가 필요한 경우 만들어서 전달 (가능하면)
        if sig is not None and len(sig.parameters) >= 2:
            # __init__(self, card_manager: CardManager) 스타일
            try:
                # 카드 매니저 가져오기
                cm_mod = importlib.import_module("card.data.Card_Loading")
                CardManager = getattr(cm_mod, "CardManager", None)
                card_manager = CardManager() if CardManager else None
                if card_manager is None:
                    continue
                return DeckManager(card_manager)
            except Exception:
                continue
        else:
            # 매개변수 없는 생성자라면 바로 생성
            try:
                return DeckManager()
            except Exception:
                continue
    return None


# ─────────────────────────────────────────────────────────────
# 공개 API
def attach_deck(manager: Any, deck_manager: Optional[Any] = None) -> List[str]:
    """
    StageManager에 DeckManager를 연결하고 StagePlayer 덱 필드를 채운다.
    - deck_manager 인자를 주면 그걸 사용
    - 없으면 자동탐색으로 DeckManager 인스턴스를 만들어 사용
    - 자동탐색 실패 시, 덱은 빈 리스트로 둔다(테스트 중이면 Fake 사용 권장)
    """
    _ensure_player_deck_fields(manager)
    if deck_manager is None:
        deck_manager = _try_build_deck_manager()
    manager.deck_manager = deck_manager

    if deck_manager is None:
        # DeckManager가 아직 없는 경우
        manager.player.deck[:] = []
        manager.player.deck_instance_ids[:] = []
        return []

    card_ids, inst_ids = _get_deck_ids(deck_manager)
    manager.player.deck[:] = card_ids
    manager.player.deck_instance_ids[:] = inst_ids
    return card_ids


def award_card(manager: Any, card_id: str) -> List[str]:
    """
    카드 보상 지급: DeckManager와 StagePlayer.deck 양쪽 반영
    - 인스턴스형 DM이면 append_cards([card_id]) 우선 시도
    - 문자열형 DM이면 master_deck_ids 에 추가(append_cards가 있으면 그걸 사용)
    """
    dm = getattr(manager, "deck_manager", None)

    if dm:
        # 1) append_cards([card_id]) 시도(최신 템플릿)
        fn = getattr(dm, "append_cards", None)
        if callable(fn):
            try:
                fn([card_id])
            except Exception:
                pass
        else:
            # 2) add_card / add_to_deck / push_card 등 시그니처 다른 구현 대응
            for name in ("add_card", "add_to_deck", "push_card", "append_card"):
                f = getattr(dm, name, None)
                if callable(f):
                    try:
                        f(card_id)
                        break
                    except Exception:
                        pass
            else:
                # 3) 마지막 수단: 문자열형이라면 master_deck_ids에 직접 추가
                if hasattr(dm, "master_deck_ids") and isinstance(dm.master_deck_ids, list):
                    if card_id not in dm.master_deck_ids:
                        dm.master_deck_ids.append(card_id)

    # StagePlayer 갱신
    _ensure_player_deck_fields(manager)
    if card_id not in manager.player.deck:
        manager.player.deck.append(card_id)
    return manager.player.deck
