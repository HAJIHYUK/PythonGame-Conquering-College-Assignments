from dataclasses import dataclass
from typing import Iterable, Dict, List, Optional


@dataclass(frozen=True)
class RelicDef:
    key: str
    name: str
    desc: str


# 기본 유물 --------------------------------------------------------------------

RELIC_FREE_MEAL = RelicDef(
    key="free_meal_pass",      # StagePlayer와 동일 키
    name="학식 무료 이용권",
    desc="최대 HP +20 (영구)"
)

RELIC_EXAM_ARCHIVE = RelicDef(
    key="exam_archive",        # StagePlayer와 동일 키
    name="족보 모음집",
    desc="기본 최대 MP +2 (영구)"
)

# 신규 유물 --------------------------------------------------------------------

# 1) 모든 몬스터에서 등장하는 '학생증' (방어력 +10, 10% 확률)
RELIC_STUDENT_ID = RelicDef(
    key="student_id",
    name="학생증",
    desc="방어력 +10 (영구). 모든 몬스터 전투 종료 시 10% 확률로 등장."
)

# 2) 최종 보스(교수님)에게서만 등장하는 '졸업장' (공격력 +10, 10% 확률)
RELIC_DIPLOMA = RelicDef(
    key="diploma",
    name="졸업장",
    desc="공격력 +10 (영구). 최종 보스 전투 종료 시 10% 확률로만 등장."
)

# 3) 에픽 몬스터(커피차)에게서만 등장하는 '1등 경품 쿠폰'
#    (모든 카드의 MP 사용량 -1, 10% 확률)
RELIC_FIRST_PRIZE_COUPON = RelicDef(
    key="first_prize_coupon",
    name="1등 경품 쿠폰",
    desc="모든 카드의 MP 사용량 -1 (최소 0까지). "
         "에픽 몬스터(커피차) 전투 종료 시 10% 확률로만 등장."
)

# 전체 유물 목록 --------------------------------------------------------------

ALL_RELICS: tuple[RelicDef, ...] = (
    RELIC_FREE_MEAL,
    RELIC_EXAM_ARCHIVE,
    RELIC_STUDENT_ID,
    RELIC_DIPLOMA,
    RELIC_FIRST_PRIZE_COUPON,
)

# 유물 딕셔너리 (UI에서 사용하기 편함)
RELIC_DEFINITIONS: Dict[str, Dict[str, str]] = {
    "free_meal_pass": {"name": "학식 무료 이용권", "description": "최대 HP +20 (영구)"},
    "exam_archive": {"name": "족보 모음집", "description": "기본 최대 MP +2 (영구)"},
    "student_id": {"name": "학생증", "description": "방어력 +10 (영구)"},
    "diploma": {"name": "졸업장", "description": "공격력 +10 (영구)"},
    "first_prize_coupon": {"name": "1등 경품 쿠폰", "description": "모든 카드의 MP 사용량 -1"},
}


def get_relic_by_key(key: str) -> Optional[RelicDef]:
    for r in ALL_RELICS:
        if r.key == key:
            return r
    return None


def all_relic_keys() -> List[str]:
    return [r.key for r in ALL_RELICS]


# 몬스터 타입 상수 (StageMonsterInfo.type 과 1:1 매칭) ------------------------

MONSTER_TYPE_NORMAL = "normal"
MONSTER_TYPE_MID_BOSS = "mid_boss"
MONSTER_TYPE_FINAL_BOSS = "final_boss"
MONSTER_TYPE_EPIC = "epic"

# 각 몬스터 타입별 유물 드랍 확률 테이블
# key: monster_type, value: { relic_key: rate }

RELIC_DROP_TABLE: Dict[str, Dict[str, float]] = {
    # 일반 몬스터(전공책 포함) : 학생증만 10%
    MONSTER_TYPE_NORMAL: {
        RELIC_STUDENT_ID.key: 0.10,
    },
    # 중간 보스 : 학생증 10%, 졸업장 10%
    MONSTER_TYPE_MID_BOSS: {
        RELIC_STUDENT_ID.key: 0.10,
        RELIC_DIPLOMA.key: 0.10,
    },
    # 최종 보스 : 학생증 10%, 졸업장 10%
    MONSTER_TYPE_FINAL_BOSS: {
        RELIC_STUDENT_ID.key: 0.10,
        RELIC_DIPLOMA.key: 0.10,
    },
    # 에픽 몬스터(커피차) : 학생증 10%, 1등 경품 쿠폰 10%
    MONSTER_TYPE_EPIC: {
        RELIC_STUDENT_ID.key: 0.10,
        RELIC_FIRST_PRIZE_COUPON.key: 0.10,
    },
}


def get_relic_drop_table(monster_type: str) -> Dict[str, float]:
    """
    몬스터 타입에 해당하는 유물 드랍 테이블을 반환한다.
    반환되는 dict:
        key  : relic key (예: "student_id")
        value: 드랍 확률(0.0 ~ 1.0)
    """
    return RELIC_DROP_TABLE.get(monster_type, {})


# 세트 효과 유틸 --------------------------------------------------------------


def has_student_id_and_diploma(owned_relic_keys: Iterable[str]) -> bool:
    """
    '학생증'과 '졸업장' 두 유물을 모두 가지고 있는지 확인.
    """
    key_set = set(owned_relic_keys)
    return (
        RELIC_STUDENT_ID.key in key_set
        and RELIC_DIPLOMA.key in key_set
    )


def has_all_relics(owned_relic_keys: Iterable[str]) -> bool:
    """
    전체 유물을 모두 보유했는지 여부를 확인.
    """
    key_set = set(owned_relic_keys)
    return all(r.key in key_set for r in ALL_RELICS)


def calc_set_effects(owned_relic_keys: Iterable[str]) -> Dict[str, float]:
    """
    세트 효과를 계산해서 dict로 반환한다.

    반환 예시:
        {
            "extra_def": 10,           # 학생증 + 졸업장 세트 효과
            "all_stat_multiplier": 1.1 # 모든 유물 보유 시 10% 증가
        }
    """
    result: Dict[str, float] = {}

    # 학생증 + 졸업장 세트 효과 : 방어력 +10
    if has_student_id_and_diploma(owned_relic_keys):
        result["extra_def"] = 10

    # 모든 유물 풀세트 효과 : 모든 능력치 10% 증가
    if has_all_relics(owned_relic_keys):
        result["all_stat_multiplier"] = 1.10

    return result
