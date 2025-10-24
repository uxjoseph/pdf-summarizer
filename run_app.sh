#!/bin/bash

# PDF 연구 요약기 자동 실행 스크립트
# 가상환경 활성화와 앱 실행을 자동으로 처리합니다

echo "🚀 PDF 연구 요약기 시작"
echo "======================================="

# 현재 디렉토리 확인
if [ ! -d ".venv" ]; then
    echo "❌ 오류: .venv 폴더를 찾을 수 없습니다."
    echo "📍 현재 위치: $(pwd)"
    echo ""
    echo "해결 방법:"
    echo "1. 올바른 디렉토리로 이동: cd my_python_app"
    echo "2. 다시 실행: ./run_app.sh"
    exit 1
fi

# 가상환경 활성화 확인
echo "🔍 가상환경 상태 확인 중..."
if [ ! -f ".venv/bin/activate" ]; then
    echo "❌ 가상환경 설정에 문제가 있습니다."
    echo "다음 명령어로 가상환경을 다시 생성하세요:"
    echo "python3 -m venv .venv"
    exit 1
fi

echo "✅ 가상환경 발견"

# 가상환경 활성화
echo "🔄 가상환경 활성화 중..."
source .venv/bin/activate

# 필수 패키지 설치 확인
echo "📦 필수 패키지 설치 상태 확인 중..."
python -c "import pdfminer.high_level" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️ pdfminer.six가 설치되지 않았습니다. 설치 중..."
    pip install pdfminer.six
fi

python -c "import ocrmypdf" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️ ocrmypdf가 설치되지 않았습니다. 설치 중..."
    pip install ocrmypdf
fi

python -c "import customtkinter" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️ customtkinter가 설치되지 않았습니다. 설치 중..."
    pip install customtkinter
fi

echo "✅ 모든 패키지가 준비되었습니다!"
echo ""
echo "🖥️ GUI 앱을 시작합니다..."
echo "======================================="

# 앱 실행
python src/main.py
