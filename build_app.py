#!/usr/bin/env python3
"""
PDF 연구 요약기 배포용 앱 빌드 스크립트
macOS Apple Silicon 사용자용 .app 번들 생성
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def clean_build_directories():
    """기존 빌드 디렉토리 정리"""
    print("🧹 기존 빌드 파일 정리 중...")
    
    directories_to_clean = ['build', 'dist', '__pycache__']
    files_to_clean = ['*.spec']
    
    for directory in directories_to_clean:
        if os.path.exists(directory):
            shutil.rmtree(directory)
            print(f"   ✅ {directory} 폴더 삭제")
    
    # .spec 파일들 삭제
    for spec_file in Path('.').glob('*.spec'):
        spec_file.unlink()
        print(f"   ✅ {spec_file.name} 파일 삭제")

def create_app_icon():
    """앱 아이콘 생성 (간단한 텍스트 아이콘)"""
    print("🎨 앱 아이콘 준비 중...")
    # 실제 프로젝트에서는 .icns 파일을 사용하지만, 
    # 지금은 기본 아이콘을 사용합니다
    return None

def build_macos_app():
    """macOS .app 번들 생성"""
    print("🔨 macOS 앱 번들 생성 중...")
    
    # PyInstaller 명령어 구성
    cmd = [
        'pyinstaller',
        '--onedir',                    # 한 폴더에 모든 파일 포함
        '--windowed',                  # GUI 앱 (콘솔 창 없음)
        '--name=PDF연구요약기',         # 앱 이름
        '--add-data=prevention.md:.',  # 추가 데이터 파일
        '--hidden-import=pdfminer.high_level',    # 숨겨진 import
        '--hidden-import=pdfminer.pdfparser',
        '--hidden-import=ocrmypdf',
        '--hidden-import=customtkinter',
        '--collect-all=customtkinter', # CustomTkinter 모든 파일 포함
        '--collect-all=pdfminer',      # pdfminer 모든 파일 포함 (수정)
        '--noconfirm',                 # 기존 파일 덮어쓰기 확인 없음
        'src/main.py'                  # 메인 스크립트
    ]
    
    print(f"실행 명령어: {' '.join(cmd)}")
    print("⏳ 빌드 중... (몇 분 소요될 수 있습니다)")
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ 앱 빌드 성공!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 빌드 실패: {e}")
        print(f"에러 출력: {e.stderr}")
        return False

def create_distribution_package():
    """배포용 패키지 생성"""
    print("📦 배포용 패키지 생성 중...")
    
    # 빌드된 앱 경로
    app_path = "dist/PDF연구요약기"
    
    if not os.path.exists(app_path):
        print(f"❌ 빌드된 앱을 찾을 수 없습니다: {app_path}")
        return False
    
    # 배포 폴더 생성
    dist_folder = "PDF연구요약기_macOS_배포판"
    if os.path.exists(dist_folder):
        shutil.rmtree(dist_folder)
    
    os.makedirs(dist_folder)
    
    # 앱 복사
    shutil.copytree(app_path, f"{dist_folder}/PDF연구요약기.app")
    
    # 설치 가이드 생성
    install_guide = f"""# PDF 연구 요약기 - macOS 배포판

## 📱 설치 방법

1. **보안 설정 확인**
   - 시스템 설정 → 개인정보보호 및 보안 → 보안
   - "확인되지 않은 개발자의 앱 허용" 활성화

2. **앱 설치**
   - `PDF연구요약기.app`을 Applications 폴더로 드래그
   - 또는 원하는 위치에 두고 더블클릭으로 실행

3. **첫 실행 시**
   - "확인되지 않은 개발자" 경고가 나타날 수 있음
   - 시스템 설정 → 개인정보보호 및 보안에서 "허용" 클릭

## 🚀 사용법

1. 앱 실행
2. PDF 파일을 드래그앤드롭 또는 클릭하여 선택
3. 자동으로 텍스트 추출 시작
4. 결과 확인 및 저장/복사

## 💡 주요 기능

- 📄 PDF 텍스트 자동 추출
- 🔍 OCR 기능 (스캔된 문서 지원)
- 📋 클립보드 복사
- 💾 텍스트 파일로 저장
- 🔒 개인정보 수집 없음

## 📞 문제 발생 시

- 앱이 실행되지 않으면: 터미널에서 권한 부여
  ```bash
  chmod +x "PDF연구요약기.app/Contents/MacOS/PDF연구요약기"
  ```

---

**버전**: v1.0  
**지원**: macOS 10.14 이상 (Apple Silicon 최적화)  
**개발자**: AI Assistant  
**업데이트**: 2025년 9월
"""
    
    with open(f"{dist_folder}/설치가이드.md", 'w', encoding='utf-8') as f:
        f.write(install_guide)
    
    # 압축 파일 생성
    print("🗜️ 압축 파일 생성 중...")
    shutil.make_archive(dist_folder, 'zip', '.', dist_folder)
    
    print(f"✅ 배포 패키지 생성 완료:")
    print(f"   📁 폴더: {dist_folder}/")
    print(f"   🗜️ 압축: {dist_folder}.zip")
    
    return True

def main():
    """메인 빌드 프로세스"""
    print("🚀 PDF 연구 요약기 - macOS 배포용 빌드 시작")
    print("=" * 60)
    
    # 1. 환경 확인
    if not shutil.which('pyinstaller'):
        print("❌ PyInstaller를 찾을 수 없습니다.")
        print("설치: pip install pyinstaller")
        sys.exit(1)
    
    # 2. 정리
    clean_build_directories()
    
    # 3. 아이콘 준비
    create_app_icon()
    
    # 4. 앱 빌드
    if not build_macos_app():
        print("❌ 앱 빌드에 실패했습니다.")
        sys.exit(1)
    
    # 5. 배포 패키지 생성
    if not create_distribution_package():
        print("❌ 배포 패키지 생성에 실패했습니다.")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("🎉 배포용 앱 생성 완료!")
    print("\n📦 생성된 파일:")
    print("   • PDF연구요약기_macOS_배포판.zip")
    print("   • PDF연구요약기_macOS_배포판/")
    print("\n🚀 사용자에게 .zip 파일을 전달하세요!")
    

if __name__ == "__main__":
    main()
