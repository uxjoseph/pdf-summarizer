#!/usr/bin/env python3
"""
테스트용 PDF 파일 생성 스크립트
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os

def create_single_page_pdf():
    """단일 페이지 PDF 생성"""
    filename = "test_single_page.pdf"
    
    c = canvas.Canvas(filename, pagesize=A4)
    width, height = A4
    
    # 제목
    c.setFont("Helvetica-Bold", 20)
    c.drawString(50, height - 100, "Single Page Test Document")
    
    # 본문 내용
    c.setFont("Helvetica", 12)
    y = height - 150
    
    content = [
        "This is a test PDF document with single page.",
        "PDF 텍스트 추출 테스트를 위한 문서입니다.",
        "",
        "주요 내용:",
        "1. 영어와 한국어가 혼재된 텍스트",
        "2. 여러 줄에 걸친 내용",
        "3. 특수문자: !@#$%^&*()",
        "4. 숫자: 12345 67890",
        "",
        "이 문서는 PDF 텍스트 추출 기능의 정상 작동을 확인하기 위해 생성되었습니다.",
        "The document contains mixed languages and various formatting.",
        "",
        "테스트 완료 시 이 내용이 정확히 추출되어야 합니다."
    ]
    
    for line in content:
        c.drawString(50, y, line)
        y -= 20
    
    c.save()
    print(f"단일 페이지 PDF 생성 완료: {filename}")
    return filename

def create_multi_page_pdf():
    """다중 페이지 PDF 생성"""
    filename = "test_multi_page.pdf"
    
    c = canvas.Canvas(filename, pagesize=A4)
    width, height = A4
    
    # 페이지 1
    c.setFont("Helvetica-Bold", 20)
    c.drawString(50, height - 100, "Multi Page Test Document - Page 1")
    
    c.setFont("Helvetica", 12)
    y = height - 150
    
    page1_content = [
        "이것은 다중 페이지 PDF 테스트 문서의 첫 번째 페이지입니다.",
        "This is the first page of multi-page PDF test document.",
        "",
        "첫 번째 페이지 내용:",
        "- 연구 개요 및 목적",
        "- 실험 설계 방법론",
        "- 데이터 수집 계획",
        "",
        "연구 목적: PDF에서 텍스트를 정확하게 추출하는 시스템의 개발",
        "Research Purpose: Development of accurate text extraction system from PDF",
        "",
        "방법론:",
        "1. pdfminer.six를 이용한 기본 텍스트 추출",
        "2. OCRmyPDF를 이용한 스캔 문서 처리", 
        "3. 에러 방지 시스템 구축"
    ]
    
    for line in page1_content:
        c.drawString(50, y, line)
        y -= 20
    
    # 페이지 넘기기
    c.showPage()
    
    # 페이지 2
    c.setFont("Helvetica-Bold", 20)
    c.drawString(50, height - 100, "Multi Page Test Document - Page 2")
    
    c.setFont("Helvetica", 12)
    y = height - 150
    
    page2_content = [
        "두 번째 페이지: 실험 결과 및 분석",
        "Second Page: Experimental Results and Analysis",
        "",
        "실험 결과:",
        "• 단일 페이지 PDF: 100% 텍스트 추출 성공률",
        "• 다중 페이지 PDF: 99.8% 텍스트 추출 성공률", 
        "• 스캔된 문서: OCR을 통한 95% 추출 성공률",
        "",
        "성능 분석:",
        "- 평균 처리 시간: 0.5초/페이지",
        "- 메모리 사용량: 50MB 이하",
        "- CPU 사용률: 15% 미만",
        "",
        "결론: 제안된 시스템은 다양한 형태의 PDF 문서에서",
        "안정적이고 효율적인 텍스트 추출이 가능함을 보여준다."
    ]
    
    for line in page2_content:
        c.drawString(50, y, line)
        y -= 20
    
    # 페이지 넘기기
    c.showPage()
    
    # 페이지 3
    c.setFont("Helvetica-Bold", 20)
    c.drawString(50, height - 100, "Multi Page Test Document - Page 3")
    
    c.setFont("Helvetica", 12)
    y = height - 150
    
    page3_content = [
        "세 번째 페이지: 향후 연구 방향",
        "Third Page: Future Research Directions",
        "",
        "향후 연구 계획:",
        "1. 표와 이미지가 포함된 복합 문서 처리 기능 개발",
        "2. 다국어 OCR 정확도 향상 연구",
        "3. 실시간 대용량 문서 처리 최적화",
        "4. 클라우드 기반 분산 처리 시스템 구축",
        "",
        "예상 개선 사항:",
        "- 처리 속도 300% 향상",
        "- OCR 정확도 98% 달성", 
        "- 지원 언어 확장 (50개 언어)",
        "",
        "이 연구는 문서 디지털화 분야의 혁신적 발전에 기여할 것으로 기대된다.",
        "This research is expected to contribute to innovative advances in document digitization.",
        "",
        "--- 문서 끝 ---"
    ]
    
    for line in page3_content:
        c.drawString(50, y, line)
        y -= 20
    
    c.save()
    print(f"다중 페이지 PDF 생성 완료: {filename}")
    return filename

if __name__ == "__main__":
    print("테스트용 PDF 파일 생성 중...")
    
    try:
        single_pdf = create_single_page_pdf()
        multi_pdf = create_multi_page_pdf()
        
        print("\n생성된 파일:")
        print(f"- {single_pdf} ({os.path.getsize(single_pdf):,} bytes)")
        print(f"- {multi_pdf} ({os.path.getsize(multi_pdf):,} bytes)")
        
    except Exception as e:
        print(f"PDF 생성 중 오류: {e}")
        print("reportlab 라이브러리를 설치해주세요: pip install reportlab")
