from dataclasses import dataclass
from typing import List

@dataclass
class StageMonsterInfo:
    """
    스테이지에서 전투 전, battle 쪽 Monster를 만들 때 넘겨줄 기본 스펙.
    - stage_id     : 1~10 라운드 번호
    - monster_id   : battle/data/monsters.json 에서 사용할 ID
    - name         : 표시용 이름
    - hp           : 기본 체력
    - attack_power : 기본 공격력 (attack_power)
    - block        : 기본 방어력(= Monster.block 초기값)
    - type         : "normal" / "mid_boss" / "final_boss" / "coffee" / "epic"
                     (※ 기존 형태 유지. 필요시 "epic"만 추가 사용)
    """
    stage_id: int
    monster_id: str
    name: str
    hp: int
    attack_power: int
    block: int
    type: str


# 여러 마리를 한 번에 보낼 수 있도록 추가한 웨이브 DTO
@dataclass
class StageEncounter:
    """
    한 라운드에 등장하는 몬스터 묶음(웨이브) 정보.
    - stage_id : 라운드 번호
    - monsters : StageMonsterInfo 리스트 (1~N)
    - bg       : 배경 파일명
    - has_epic : 에픽(커피차) 포함 여부 배너 표기용
    """
    stage_id: int
    monsters: List[StageMonsterInfo]
    bg: str
    has_epic: bool = False
