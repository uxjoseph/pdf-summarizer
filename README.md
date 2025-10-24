# PDF 요약기

OpenAI GPT를 활용한 PDF 연구 논문 요약 애플리케이션

## 주요 기능

- PDF 파일에서 텍스트 자동 추출
- OpenAI GPT-4를 활용한 지능형 요약
- 깔끔하고 직관적인 사용자 인터페이스
- macOS 네이티브 앱 지원

## 기술 스택

- Python 3.11+
- CustomTkinter (UI)
- PyMuPDF (PDF 처리)
- OpenAI API (GPT-4)
- PyInstaller (앱 빌드)

## 설치 방법

### 개발 환경 설정

```bash
# 가상환경 생성
python3 -m venv venv

# 가상환경 활성화
source venv/bin/activate  # macOS/Linux
# 또는
venv\Scripts\activate  # Windows

# 의존성 설치
pip install -r requirements.txt
```

### OpenAI API 키 설정

애플리케이션 실행 시 API 키 입력이 필요합니다.

## 사용 방법

### 개발 모드 실행

```bash
python main.py
```

### 앱 빌드

```bash
# 일반 빌드
python build_app.py

# 보안 강화 빌드 (권장)
python build_app_secure.py
```

빌드된 앱은 `dist/` 폴더에 생성됩니다.

## 프로젝트 구조

```
my_python_app/
├── src/              # 소스 코드
├── main.py           # 애플리케이션 진입점
├── requirements.txt  # Python 의존성
├── build_app.py      # 앱 빌드 스크립트
└── README.md         # 프로젝트 문서
```

## 문서

- [PRD (제품 요구사항 명세서)](prd.md)
- [디자인 가이드](design.md)
- [배포 가이드](README_배포.md)
- [문제 예방 가이드](prevention.md)

## 라이선스

이 프로젝트는 교육 목적으로 제작되었습니다.

## 기여

이슈 및 풀 리퀘스트를 환영합니다!

