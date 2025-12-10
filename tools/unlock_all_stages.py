"""tools/unlock_all_stages.py
백업을 만들고 `stage/data/stage_save.json`의 `stage.current_round`를 마지막 라운드(총 라운드 수)로 설정합니다.
실행 예: python tools/unlock_all_stages.py --apply
되돌리기: python tools/unlock_all_stages.py --restore
"""
import json
import shutil
import os
import argparse

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAVE_PATH = os.path.join(BASE, 'stage', 'data', 'stage_save.json')
STAGES_PATH = os.path.join(BASE, 'stage', 'data', 'stages.json')
BACKUP_PATH = SAVE_PATH + '.backup'


def load_json(p):
    with open(p, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_json(p, data):
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_total_rounds():
    data = load_json(STAGES_PATH)
    rounds = data.get('rounds', [])
    return len(rounds) if rounds else 10


def apply_unlock():
    if not os.path.isfile(SAVE_PATH):
        print('세이브 파일을 찾을 수 없습니다:', SAVE_PATH)
        return
    if not os.path.isfile(BACKUP_PATH):
        shutil.copy2(SAVE_PATH, BACKUP_PATH)
        print('백업 생성:', BACKUP_PATH)
    data = load_json(SAVE_PATH)
    total = get_total_rounds()
    if 'stage' not in data:
        data['stage'] = {}
    data['stage']['current_round'] = total
    data['stage']['total_rounds'] = total
    save_json(SAVE_PATH, data)
    print(f'적용 완료: current_round을 {total}로 설정했습니다.')


def restore_backup():
    if os.path.isfile(BACKUP_PATH):
        shutil.copy2(BACKUP_PATH, SAVE_PATH)
        print('복원 완료: 백업에서 세이브 파일을 복원했습니다.')
    else:
        print('백업 파일이 없습니다:', BACKUP_PATH)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--apply', action='store_true', help='모든 스테이지 열기 적용')
    parser.add_argument('--restore', action='store_true', help='백업에서 복원')
    args = parser.parse_args()
    if args.apply:
        apply_unlock()
    elif args.restore:
        restore_backup()
    else:
        print('사용법: --apply 또는 --restore')
