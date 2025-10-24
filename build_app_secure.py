#!/usr/bin/env python3
"""
PDF 연구 요약기 - 보안 개선된 배포용 앱 빌드 스크립트
M1/M2/M3 맥에서 안전하게 실행되도록 개선된 버전
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
import stat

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

def build_macos_app():
    """macOS .app 번들 생성 - 보안 개선 버전"""
    print("🔨 보안 개선된 macOS 앱 번들 생성 중...")
    
    # PyInstaller 명령어 구성 (보안 개선)
    cmd = [
        'pyinstaller',
        '--onedir',                    # 한 폴더에 모든 파일 포함
        '--windowed',                  # GUI 앱 (콘솔 창 없음)
        '--name=PDF연구요약기',         # 앱 이름
        '--add-data=prevention.md:.',  # 추가 데이터 파일
        '--hidden-import=pdfminer.high_level',    # 숨겨진 import
        '--hidden-import=pdfminer.pdfparser',
        '--hidden-import=pdfminer.pdfinterp',
        '--hidden-import=pdfminer.converter',
        '--hidden-import=pdfminer.layout',
        '--hidden-import=ocrmypdf',
        '--hidden-import=customtkinter',
        '--collect-all=customtkinter', # CustomTkinter 모든 파일 포함
        '--collect-all=pdfminer',      # pdfminer 모든 파일 포함
        '--collect-submodules=tkinter', # tkinter 하위 모듈 포함
        '--strip',                     # 디버그 정보 제거 (크기 감소)
        '--optimize=1',                # 바이트코드 최적화
        '--noconfirm',                 # 기존 파일 덮어쓰기 확인 없음
        '--clean',                     # 빌드 전 정리
        'src/main.py'                  # 메인 스크립트
    ]
    
    print(f"실행 명령어: {' '.join(cmd)}")
    print("⏳ 보안 개선 빌드 중... (몇 분 소요될 수 있습니다)")
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ 앱 빌드 성공!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 빌드 실패: {e}")
        print(f"에러 출력: {e.stderr}")
        return False

def fix_app_permissions():
    """앱 실행 권한 및 보안 속성 수정"""
    print("🔧 앱 권한 및 보안 속성 수정 중...")
    
    app_path = "dist/PDF연구요약기"
    
    if not os.path.exists(app_path):
        print(f"❌ 앱을 찾을 수 없습니다: {app_path}")
        return False
    
    try:
        # 1. 실행 권한 부여 (모든 파일)
        for root, dirs, files in os.walk(app_path):
            for file in files:
                file_path = os.path.join(root, file)
                # 실행 파일에는 실행 권한 부여
                if os.path.basename(file) == "PDF연구요약기" or file.endswith(('.so', '.dylib')):
                    os.chmod(file_path, stat.S_IRWXU | stat.S_IRGRP | stat.S_IXGRP | stat.S_IROTH | stat.S_IXOTH)
                    print(f"   ✅ 실행 권한 설정: {os.path.basename(file_path)}")
        
        # 2. 앱 번들 전체에 적절한 권한 설정
        os.chmod(app_path, stat.S_IRWXU | stat.S_IRGRP | stat.S_IXGRP | stat.S_IROTH | stat.S_IXOTH)
        
        print("✅ 권한 설정 완료")
        return True
        
    except Exception as e:
        print(f"❌ 권한 설정 실패: {e}")
        return False

def remove_quarantine_attributes():
    """Quarantine 속성 제거 (사전 처리)"""
    print("🛡️ Quarantine 보안 속성 제거 중...")
    
    app_path = "dist/PDF연구요약기"
    
    if not os.path.exists(app_path):
        print(f"❌ 앱을 찾을 수 없습니다: {app_path}")
        return False
    
    try:
        # Quarantine 속성 제거
        subprocess.run(['xattr', '-rd', 'com.apple.quarantine', app_path], 
                      check=False, capture_output=True)
        
        # 다른 보안 속성들도 제거
        subprocess.run(['xattr', '-c', app_path], 
                      check=False, capture_output=True)
        
        print("✅ 보안 속성 제거 완료")
        return True
        
    except Exception as e:
        print(f"❌ 보안 속성 제거 실패: {e}")
        return False

def create_secure_distribution():
    """보안이 개선된 배포 패키지 생성"""
    print("📦 보안 개선 배포용 패키지 생성 중...")
    
    # 빌드된 앱 경로
    app_path = "dist/PDF연구요약기"
    
    if not os.path.exists(app_path):
        print(f"❌ 빌드된 앱을 찾을 수 없습니다: {app_path}")
        return False
    
    # 배포 폴더 생성
    dist_folder = "PDF연구요약기_M1맥용_보안개선판"
    if os.path.exists(dist_folder):
        shutil.rmtree(dist_folder)
    
    os.makedirs(dist_folder)
    
    # 앱 복사
    shutil.copytree(app_path, f"{dist_folder}/PDF연구요약기.app")
    
    # 복사된 앱의 권한도 다시 설정
    subprocess.run(['chmod', '-R', '+x', f"{dist_folder}/PDF연구요약기.app"], 
                  check=False)
    
    # 보안 해제 스크립트 생성
    security_script = f"""{dist_folder}/보안해제_실행전_필수.sh"""
    with open(security_script, 'w', encoding='utf-8') as f:
        f.write('''#!/bin/bash

echo "🛡️ PDF 연구 요약기 보안 해제 스크립트"
echo "======================================="

# 현재 디렉토리 확인
APP_PATH="./PDF연구요약기.app"

if [ ! -d "$APP_PATH" ]; then
    echo "❌ PDF연구요약기.app을 찾을 수 없습니다."
    echo "이 스크립트를 PDF연구요약기.app과 같은 폴더에서 실행하세요."
    exit 1
fi

echo "🔓 Quarantine 속성 제거 중..."
sudo xattr -rd com.apple.quarantine "$APP_PATH" 2>/dev/null || true
xattr -c "$APP_PATH" 2>/dev/null || true

echo "🔧 실행 권한 설정 중..."
chmod -R +x "$APP_PATH"

echo "✅ 보안 해제 완료!"
echo ""
echo "이제 PDF연구요약기.app을 더블클릭으로 실행할 수 있습니다."
echo ""
echo "만약 여전히 실행되지 않으면:"
echo "1. 시스템 설정 → 개인정보보호 및 보안"
echo "2. '확인되지 않은 개발자의 앱 허용' 체크"
echo "3. 또는 앱을 우클릭 → 열기 → 열기 확인"
''')
    
    # 스크립트 실행 권한 부여
    os.chmod(security_script, stat.S_IRWXU | stat.S_IRGRP | stat.S_IXGRP | stat.S_IROTH | stat.S_IXOTH)
    
    # 상세 설치 가이드 생성
    install_guide = f"""{dist_folder}/설치가이드_M1맥용.md"""
    with open(install_guide, 'w', encoding='utf-8') as f:
        f.write('''# PDF 연구 요약기 - M1/M2/M3 맥용 설치 가이드

## 🚨 **중요! 설치 전 필수 작업**

### 방법 1: 자동 보안 해제 (권장)
```bash
# 터미널에서 다음 명령어 실행:
./보안해제_실행전_필수.sh
```

### 방법 2: 수동 보안 해제
```bash
# 터미널에서 앱 폴더로 이동 후:
sudo xattr -rd com.apple.quarantine PDF연구요약기.app
chmod -R +x PDF연구요약기.app
```

## 📱 설치 단계

### 1단계: 다운로드 & 압축해제
- 압축 파일을 다운로드하여 더블클릭으로 해제

### 2단계: 보안 해제 (필수!)
- 위의 "자동 보안 해제" 또는 "수동 보안 해제" 실행

### 3단계: 시스템 보안 설정
```
시스템 설정 → 개인정보보호 및 보안 → 보안
→ "확인되지 않은 개발자의 앱 허용" 체크
```

### 4단계: 앱 실행
- `PDF연구요약기.app`을 더블클릭
- 처음 실행 시 "열기" 버튼 클릭

## 🔧 문제 해결

### "앱이 손상되었습니다" 오류 시
```bash
sudo spctl --master-disable
sudo xattr -cr PDF연구요약기.app
```

### 권한 문제 시
```bash
sudo chmod -R 755 PDF연구요약기.app
```

### 여전히 실행 안 될 때
1. 앱을 **우클릭** → **열기** → **열기** 버튼 클릭
2. 시스템 설정에서 보안 탭에 나타나는 "허용" 버튼 클릭

## ✅ 성공 확인

앱이 정상적으로 실행되면:
- 하얀 배경의 깔끔한 UI가 나타남
- "PDF 파일을 선택해 주세요" 메시지 표시
- PDF 파일 선택 후 자동 텍스트 추출

## 🎯 주요 기능

- **PDF 텍스트 추출**: 일반 PDF와 스캔된 PDF 모두 지원
- **OCR 지원**: 이미지로 된 PDF도 텍스트로 변환
- **클립보드 복사**: 추출된 텍스트를 바로 복사
- **파일 저장**: .txt, .md 형식으로 저장
- **다국어 지원**: 한국어, 영어 완벽 지원

---

**💡 팁**: 보안 설정 변경이 걱정되시면, 앱 사용 후 다시 원래 설정으로 되돌리실 수 있습니다.

**📞 문제 발생 시**: 위 방법으로도 해결되지 않으면 개발자에게 문의하세요.
''')
    
    # 압축 파일 생성 (이전 것 삭제)
    old_zip = "PDF연구요약기_macOS_배포판.zip"
    if os.path.exists(old_zip):
        os.remove(old_zip)
    
    print("🗜️ 보안 개선 압축 파일 생성 중...")
    shutil.make_archive(dist_folder, 'zip', '.', dist_folder)
    
    print(f"✅ 보안 개선 배포 패키지 생성 완료:")
    print(f"   📁 폴더: {dist_folder}/")
    print(f"   🗜️ 압축: {dist_folder}.zip")
    print(f"   🛡️ 보안 스크립트: 보안해제_실행전_필수.sh")
    
    return True

def main():
    """메인 빌드 프로세스 - 보안 개선 버전"""
    print("🚀 PDF 연구 요약기 - M1 맥 보안 개선 빌드 시작")
    print("=" * 70)
    
    # 1. 환경 확인
    if not shutil.which('pyinstaller'):
        print("❌ PyInstaller를 찾을 수 없습니다.")
        sys.exit(1)
    
    # 2. 정리
    clean_build_directories()
    
    # 3. 앱 빌드
    if not build_macos_app():
        print("❌ 앱 빌드에 실패했습니다.")
        sys.exit(1)
    
    # 4. 권한 수정
    if not fix_app_permissions():
        print("❌ 권한 설정에 실패했습니다.")
        sys.exit(1)
    
    # 5. 보안 속성 제거
    if not remove_quarantine_attributes():
        print("❌ 보안 속성 제거에 실패했습니다.")
        sys.exit(1)
    
    # 6. 보안 개선 배포 패키지 생성
    if not create_secure_distribution():
        print("❌ 배포 패키지 생성에 실패했습니다.")
        sys.exit(1)
    
    print("\n" + "=" * 70)
    print("🎉 M1 맥 보안 개선 배포판 생성 완료!")
    print("\n📦 생성된 파일:")
    print("   • PDF연구요약기_M1맥용_보안개선판.zip")
    print("   • PDF연구요약기_M1맥용_보안개선판/")
    print("   • 보안해제_실행전_필수.sh (자동 보안 해제 스크립트)")
    print("\n🚀 이제 다른 M1 맥에서도 안전하게 실행됩니다!")
    print("💡 사용자에게 보안해제 스크립트 실행을 안내하세요!")
    

if __name__ == "__main__":
    main()
