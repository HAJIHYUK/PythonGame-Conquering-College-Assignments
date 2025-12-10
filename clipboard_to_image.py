#!/usr/bin/env python3
"""
Clipboard에서 이미지를 읽어 assets 폴더에 저장
"""
import os
from PIL import Image, ImageGrab
from pathlib import Path

assets_dir = Path(__file__).parent / "ui" / "assets" / "images"
assets_dir.mkdir(parents=True, exist_ok=True)

# Clipboard에서 이미지 가져오기
try:
    img = ImageGrab.grabclipboard()
    if img:
        # 파일로 저장
        save_path = assets_dir / "student_a_face.png"
        img.save(save_path)
        print(f"✓ 이미지 저장 완료: {save_path}")
        print(f"  크기: {img.size}")
    else:
        print("✗ Clipboard에 이미지가 없습니다")
except Exception as e:
    print(f"✗ 오류: {e}")
