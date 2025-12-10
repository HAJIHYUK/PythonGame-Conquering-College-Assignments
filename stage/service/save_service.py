import json
import os

from .stage_service import StageManager

# 이 파일 기준으로 상위(stage) 폴더
BASE_DIR = os.path.dirname(os.path.dirname(__file__))   # .../stage
DATA_DIR = os.path.join(BASE_DIR, "data")
DEFAULT_SAVE_FILE = os.path.join(DATA_DIR, "stage_save.json")


def save_stage(stage_manager: StageManager, filename: str | None = None):
    """
    스테이지 진행 상황 + 플레이어 메타 정보를 JSON으로 저장.
    """
    if filename is None:
        filename = DEFAULT_SAVE_FILE

    os.makedirs(DATA_DIR, exist_ok=True)

    data = stage_manager.to_dict()

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"[스테이지] 저장 완료: {filename}")


def load_stage(filename: str | None = None) -> StageManager | None:
    """
    JSON에서 StageManager 상태를 읽어와서 새 StageManager 객체를 만들어 반환.
    파일이 없으면 None 리턴.
    """
    if filename is None:
        filename = DEFAULT_SAVE_FILE

    if not os.path.exists(filename):
        print("[스테이지] 세이브 파일이 없습니다:", filename)
        return None

    with open(filename, "r", encoding="utf-8") as f:
        data = json.load(f)

    manager = StageManager.from_dict(data)
    print(f"[스테이지] 로드 완료: {filename}")
    return manager
