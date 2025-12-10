#!/usr/bin/env python3
"""
캐릭터 이미지를 assets 폴더에 저장하는 스크립트
"""
import os
import shutil
from pathlib import Path

# 프로젝트 루트
project_root = Path(__file__).parent
assets_images_dir = project_root / "ui" / "assets" / "images"

# assets/images 디렉토리 생성 (필요시)
assets_images_dir.mkdir(parents=True, exist_ok=True)

print(f"Asset 이미지 디렉토리: {assets_images_dir}")
print(f"디렉토리 존재 여부: {assets_images_dir.exists()}")

# 필요한 이미지 파일들
required_images = {
    "student_a_face.png": "공격형 학우 (갈색 머리 여성)",
    "student_b_face.png": "지원형 학우 (금색 머리 남성)",
    "student_c_face.png": "방어형 학우 (금색 머리 남성)"
}

print("\n필요한 이미지 파일:")
for filename, description in required_images.items():
    filepath = assets_images_dir / filename
    exists = filepath.exists()
    status = "✓ 있음" if exists else "✗ 없음"
    print(f"  {status} - {filename} ({description})")

print("\n다음 단계:")
print("1. 제공된 이미지를 다음 위치에 저장하세요:")
for filename in required_images.keys():
    print(f"   {assets_images_dir / filename}")
