import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import os
import logging
import tempfile
import subprocess
from typing import Dict, List

# PDF 텍스트 추출 라이브러리 (에러 처리 포함)
try:
    from pdfminer.high_level import extract_text
    from pdfminer.pdfparser import PDFSyntaxError
    PDF_MINER_AVAILABLE = True
except ImportError:
    PDF_MINER_AVAILABLE = False
    print("⚠️ pdfminer.six가 설치되지 않았습니다. 가상환경을 활성화하고 실행하세요.")

try:
    import ocrmypdf
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False
    print("⚠️ ocrmypdf가 설치되지 않았습니다. OCR 기능을 사용할 수 없습니다.")

# 로깅 설정
logging.basicConfig(level=logging.INFO)

class PDFSummarizerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # 윈도우 설정
        self.title("PDF 연구 요약기")
        self.geometry("900x700")
        self.resizable(False, False)
        
        # CustomTkinter 테마 설정
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("dark-blue")
        
        # 색상 정의 (모노톤 디자인)
        self.colors = {
            'bg_primary': '#ffffff',      # 메인 배경 (하얀색)
            'bg_card': '#ffffff',         # 카드 배경
            'bg_secondary': '#f8f9fa',    # 보조 배경
            'accent_dark': '#2d3748',     # 메인 어센트 (다크 그레이)
            'accent_light': '#e2e8f0',    # 연한 어센트
            'gray_border': '#e2e8f0',     # 테두리
            'gray_text': '#718096',       # 텍스트
            'gray_light': '#a0aec0',      # 연한 텍스트
            'text_primary': '#2d3748'     # 메인 텍스트
        }
        
        # 배경색 설정
        self.configure(bg=self.colors['bg_primary'])
        
        # 현재 선택된 파일
        self.selected_file = None
        
        # PDF 처리 설정
        self.max_file_size = 20 * 1024 * 1024  # 20MB 제한
        self.ocr_timeout = 60  # OCR 타임아웃 60초
        
        # UI 구성
        self.setup_ui()
    
    def setup_ui(self):
        # 메인 컨테이너
        self.main_container = ctk.CTkFrame(
            self,
            width=800,
            height=600,
            fg_color=self.colors['bg_primary'],
            corner_radius=0
        )
        self.main_container.pack(fill="both", expand=True, padx=40, pady=40)
        
        # 헤더 섹션
        self.setup_header()
        
        # 메인 카드
        self.setup_main_card()
        
        # 푸터
        self.setup_footer()
    
    def setup_header(self):
        # 헤더 프레임
        header_frame = ctk.CTkFrame(
            self.main_container,
            fg_color="transparent",
            height=150
        )
        header_frame.pack(fill="x", pady=(0, 30))
        
        # 아이콘과 타이틀 컨테이너
        icon_title_frame = ctk.CTkFrame(
            header_frame,
            fg_color="transparent",
            height=80
        )
        icon_title_frame.pack(anchor="center")
        
        # 앱 아이콘 (심플한 원형 아이콘)
        icon_frame = ctk.CTkFrame(
            icon_title_frame,
            width=48,
            height=48,
            fg_color=self.colors['accent_dark'],
            corner_radius=24
        )
        icon_frame.pack(side="left", padx=(0, 12))
        icon_frame.pack_propagate(False)
        
        icon_label = ctk.CTkLabel(
            icon_frame,
            text="📄",
            font=("Arial", 24),
            text_color="white"
        )
        icon_label.pack(expand=True)
        
        # 앱 타이틀
        title_label = ctk.CTkLabel(
            icon_title_frame,
            text="PDF 연구 요약기",
            font=("Arial", 30, "bold"),
            text_color=self.colors['text_primary']
        )
        title_label.pack(side="left", anchor="center")
        
        # 설명 텍스트
        desc_label = ctk.CTkLabel(
            header_frame,
            text="실험 보고서와 논문 PDF를 빠르게 요약하여 핵심 정보를 즉시 파악하세요.\n간단한 드래그 앤 드롭으로 시작할 수 있습니다.",
            font=("Arial", 14),
            text_color=self.colors['gray_text'],
            justify="center"
        )
        desc_label.pack(pady=(20, 0))
    
    def setup_main_card(self):
        # 메인 카드 프레임
        self.main_card = ctk.CTkFrame(
            self.main_container,
            fg_color=self.colors['bg_card'],
            corner_radius=8,
            height=350,
            border_width=1,
            border_color=self.colors['gray_border']
        )
        self.main_card.pack(fill="x", pady=(0, 20))
        self.main_card.pack_propagate(False)
        
        # 업로드 영역 (라이브러리 상태에 따라)
        self.setup_upload_area()
    
    def setup_upload_area(self):
        """라이브러리 설치 상태에 따라 업로드 영역 설정"""
        # 업로드 영역 (깔끔한 테두리)
        self.upload_frame = ctk.CTkFrame(
            self.main_card,
            fg_color=self.colors['bg_secondary'],
            border_width=1,
            border_color=self.colors['gray_border'],
            corner_radius=8,
            height=280
        )
        self.upload_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        if not PDF_MINER_AVAILABLE:
            # ⚠️ 라이브러리 없을 때 - 에러 방지 화면
            self.show_library_missing_screen()
        else:
            # ✅ 라이브러리 있을 때 - 정상 업로드 화면
            self.show_normal_upload_screen()
    
    def show_library_missing_screen(self):
        """라이브러리 미설치 시 표시할 화면"""
        # 경고 아이콘
        icon_bg = ctk.CTkFrame(
            self.upload_frame,
            width=80,
            height=80,
            fg_color="#fef2f2",  # 연한 빨간 배경
            corner_radius=40,
            border_width=2,
            border_color="#f87171"  # 빨간 테두리
        )
        icon_bg.pack(pady=(40, 20))
        icon_bg.pack_propagate(False)
        
        icon_label = ctk.CTkLabel(
            icon_bg,
            text="⚠️",
            font=("Arial", 36),
            text_color="#dc2626"  # 빨간 텍스트
        )
        icon_label.pack(expand=True)
        
        # 경고 제목
        warning_title = ctk.CTkLabel(
            self.upload_frame,
            text="필수 라이브러리가 설치되지 않았습니다",
            font=("Arial", 16, "bold"),
            text_color="#dc2626"
        )
        warning_title.pack(pady=(0, 8))
        
        # 안내 메시지
        guide_text = ctk.CTkLabel(
            self.upload_frame,
            text="PDF 텍스트 추출을 위해서는 가상환경이 활성화되어야 합니다",
            font=("Arial", 12),
            text_color=self.colors['gray_text']
        )
        guide_text.pack(pady=(0, 20))
        
        # 해결 방법 표시
        solution_frame = ctk.CTkFrame(
            self.upload_frame,
            fg_color="#f0f9ff",  # 연한 파란 배경
            corner_radius=8,
            border_width=1,
            border_color="#60a5fa"  # 파란 테두리
        )
        solution_frame.pack(fill="x", padx=20)
        
        solution_title = ctk.CTkLabel(
            solution_frame,
            text="💡 해결 방법:",
            font=("Arial", 12, "bold"),
            text_color="#1d4ed8"
        )
        solution_title.pack(anchor="w", padx=15, pady=(10, 5))
        
        steps = [
            "1. 터미널에서: cd my_python_app",
            "2. 가상환경 활성화: source .venv/bin/activate", 
            "3. 앱 재실행: python src/main.py"
        ]
        
        for step in steps:
            step_label = ctk.CTkLabel(
                solution_frame,
                text=step,
                font=("Arial", 11),
                text_color="#1e40af",
                anchor="w"
            )
            step_label.pack(anchor="w", padx=15, pady=2)
        
        # 하단 여백
        ctk.CTkLabel(solution_frame, text="", height=10).pack()
    
    def show_normal_upload_screen(self):
        """정상적인 업로드 화면"""
        # 업로드 아이콘
        icon_bg = ctk.CTkFrame(
            self.upload_frame,
            width=80,
            height=80,
            fg_color="white",
            corner_radius=40,
            border_width=1,
            border_color=self.colors['gray_border']
        )
        icon_bg.pack(pady=(50, 20))
        icon_bg.pack_propagate(False)
        
        icon_label = ctk.CTkLabel(
            icon_bg,
            text="📄",
            font=("Arial", 36),
            text_color=self.colors['gray_text']
        )
        icon_label.pack(expand=True)
        
        # 메인 텍스트
        main_text = ctk.CTkLabel(
            self.upload_frame,
            text="클릭하여 PDF 파일을 선택하세요",
            font=("Arial", 20, "bold"),
            text_color=self.colors['text_primary']
        )
        main_text.pack(pady=(0, 8))
        
        # 서브 텍스트
        sub_text = ctk.CTkLabel(
            self.upload_frame,
            text="PDF 형식만 지원됩니다",
            font=("Arial", 14),
            text_color=self.colors['gray_text']
        )
        sub_text.pack(pady=(0, 16))
        
        # 파일 제한 뱃지
        badge_frame = ctk.CTkFrame(
            self.upload_frame,
            fg_color=self.colors['bg_secondary'],
            corner_radius=6,
            height=32
        )
        badge_frame.pack()
        badge_frame.pack_propagate(False)
        
        badge_label = ctk.CTkLabel(
            badge_frame,
            text="최대 20MB · PDF 형식만 지원",
            font=("Arial", 12),
            text_color=self.colors['gray_text']
        )
        badge_label.pack(padx=12, pady=6)
        
        # 클릭 이벤트 바인딩 (라이브러리 있을 때만)
        self.upload_frame.bind("<Button-1>", self.select_file)
        # 자식 위젯들에도 클릭 이벤트 바인딩
        for widget in self.upload_frame.winfo_children():
            widget.bind("<Button-1>", self.select_file)
            for child in widget.winfo_children():
                child.bind("<Button-1>", self.select_file)
    
    def setup_footer(self):
        # 푸터
        footer_label = ctk.CTkLabel(
            self.main_container,
            text="개인정보는 수집되지 않으며, 모든 처리는 안전하게 이루어집니다.",
            font=("Arial", 12),
            text_color=self.colors['gray_light']
        )
        footer_label.pack(pady=(0, 20))
    
    def select_file(self, event=None):
        """파일 선택 다이얼로그 (라이브러리 상태 검증)"""
        # 라이브러리 미설치 시 파일 선택 차단
        if not PDF_MINER_AVAILABLE:
            messagebox.showerror(
                "기능 사용 불가", 
                "PDF 텍스트 추출 기능을 사용하려면\n가상환경을 활성화하고 필수 라이브러리를 설치해야 합니다.\n\n해결 방법:\n1. 터미널에서: cd my_python_app\n2. 가상환경 활성화: source .venv/bin/activate\n3. 앱 재실행: python src/main.py"
            )
            return
        
        file_path = filedialog.askopenfilename(
            title="PDF 파일 선택",
            filetypes=[("PDF files", "*.pdf")]
        )
        
        if file_path:
            self.handle_file(file_path)
    
    def handle_file(self, file_path):
        """파일 처리"""
        # 파일 크기 확인 (20MB 제한)
        file_size = os.path.getsize(file_path)
        if file_size > 20 * 1024 * 1024:  # 20MB
            messagebox.showerror("오류", "파일 크기는 20MB 이하여야 합니다.")
            return
        
        self.selected_file = file_path
        file_name = os.path.basename(file_path)
        
        # PDF 텍스트 추출 시도 (파일 선택 알림 제거하고 바로 처리)
        self.process_pdf_file(file_path)
    
    def validate_file(self, file_path: str) -> Dict[str, any]:
        """PDF 파일 유효성 검증"""
        try:
            # 1. 파일 존재 확인
            if not os.path.exists(file_path):
                return {"valid": False, "error": "파일이 존재하지 않습니다", "size": 0}
            
            # 2. 읽기 권한 확인
            if not os.access(file_path, os.R_OK):
                return {"valid": False, "error": "파일 읽기 권한이 없습니다", "size": 0}
            
            # 3. 파일 크기 확인
            file_size = os.path.getsize(file_path)
            if file_size == 0:
                return {"valid": False, "error": "빈 파일입니다", "size": 0}
            
            if file_size > self.max_file_size:
                return {"valid": False, "error": f"파일이 너무 큽니다 (최대 {self.max_file_size//1024//1024}MB)", "size": file_size}
            
            # 4. 파일 확장자 확인
            if not file_path.lower().endswith('.pdf'):
                return {"valid": False, "error": "PDF 파일이 아닙니다", "size": file_size}
            
            # 5. PDF 파일 시그니처 확인
            try:
                with open(file_path, 'rb') as f:
                    header = f.read(4)
                    if header != b'%PDF':
                        return {"valid": False, "error": "유효한 PDF 파일이 아닙니다", "size": file_size}
            except Exception as e:
                return {"valid": False, "error": f"파일 헤더 읽기 실패: {str(e)}", "size": file_size}
            
            return {"valid": True, "error": None, "size": file_size}
            
        except Exception as e:
            error_msg = f"파일 검증 중 오류 발생: {str(e)}"
            return {"valid": False, "error": error_msg, "size": 0}
    
    def extract_text_basic(self, file_path: str) -> Dict[str, any]:
        """기본 PDF 텍스트 추출 (pdfminer.six 사용)"""
        if not PDF_MINER_AVAILABLE:
            return {
                "success": False, 
                "text": "", 
                "error": "pdfminer.six가 설치되지 않았습니다",
                "method": "unavailable"
            }
        
        try:
            print(f"📄 PDF 텍스트 추출 시작: {os.path.basename(file_path)}")
            
            # 텍스트 추출
            text = extract_text(file_path)
            
            if not text or not text.strip():
                return {
                    "success": False, 
                    "text": "", 
                    "error": "추출된 텍스트가 없습니다 (스캔된 이미지 PDF일 가능성)",
                    "method": "pdfminer"
                }
            
            # 텍스트 정리
            cleaned_text = self._clean_text(text)
            
            print(f"✅ 기본 텍스트 추출 완료: {len(cleaned_text):,} 글자")
            return {
                "success": True, 
                "text": cleaned_text, 
                "error": None,
                "method": "pdfminer"
            }
            
        except PDFSyntaxError as e:
            error_msg = f"손상된 PDF 파일: {str(e)}"
            return {"success": False, "text": "", "error": error_msg, "method": "pdfminer"}
            
        except Exception as e:
            error_msg = f"기본 텍스트 추출 실패: {str(e)}"
            return {"success": False, "text": "", "error": error_msg, "method": "pdfminer"}
    
    def extract_text_ocr(self, file_path: str) -> Dict[str, any]:
        """OCR을 사용한 PDF 텍스트 추출"""
        if not OCR_AVAILABLE:
            return {
                "success": False, 
                "text": "", 
                "error": "ocrmypdf가 설치되지 않았습니다",
                "method": "unavailable"
            }
        
        try:
            print(f"🔍 OCR 텍스트 추출 시작: {os.path.basename(file_path)}")
            
            # OCR 처리를 위한 임시 파일 생성
            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as temp_file:
                temp_path = temp_file.name
            
            try:
                # OCRmyPDF로 텍스트가 있는 PDF 생성
                result = ocrmypdf.ocr(
                    input_file=file_path,
                    output_file=temp_path,
                    language='kor+eng',  # 한국어 + 영어
                    force_ocr=True,      # 강제 OCR 실행
                    skip_text=False,     # 기존 텍스트도 유지
                    timeout=self.ocr_timeout,
                    progress_bar=False,
                    quiet=True
                )
                
                if result != 0:
                    return {
                        "success": False, 
                        "text": "", 
                        "error": f"OCR 처리 실패 (코드: {result})",
                        "method": "ocr"
                    }
                
                # OCR 처리된 파일에서 텍스트 추출
                if PDF_MINER_AVAILABLE:
                    ocr_text = extract_text(temp_path)
                    
                    if not ocr_text or not ocr_text.strip():
                        return {
                            "success": False, 
                            "text": "", 
                            "error": "OCR 후에도 텍스트를 추출할 수 없습니다",
                            "method": "ocr"
                        }
                    
                    # 텍스트 정리
                    cleaned_text = self._clean_text(ocr_text)
                    
                    print(f"✅ OCR 텍스트 추출 완료: {len(cleaned_text):,} 글자")
                    return {
                        "success": True, 
                        "text": cleaned_text, 
                        "error": None,
                        "method": "ocr"
                    }
                else:
                    return {
                        "success": False, 
                        "text": "", 
                        "error": "pdfminer.six가 없어 OCR 결과를 읽을 수 없습니다",
                        "method": "ocr"
                    }
                
            finally:
                # 임시 파일 정리
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
                    
        except subprocess.TimeoutExpired:
            error_msg = f"OCR 처리 시간 초과 ({self.ocr_timeout}초)"
            return {"success": False, "text": "", "error": error_msg, "method": "ocr"}
            
        except Exception as e:
            error_msg = f"OCR 텍스트 추출 실패: {str(e)}"
            return {"success": False, "text": "", "error": error_msg, "method": "ocr"}
    
    def extract_text(self, file_path: str, use_ocr_fallback: bool = True) -> Dict[str, any]:
        """PDF에서 텍스트 추출 (기본 방법 + OCR 백업)"""
        # 1. 파일 유효성 검증
        validation = self.validate_file(file_path)
        if not validation["valid"]:
            return {
                "success": False, 
                "text": "", 
                "error": validation["error"],
                "method": "validation",
                "file_info": validation
            }
        
        # 2. 기본 텍스트 추출 시도
        result = self.extract_text_basic(file_path)
        
        # 3. 기본 추출이 성공했으면 반환
        if result["success"]:
            result["file_info"] = validation
            return result
        
        # 4. 기본 추출 실패 시 OCR 시도 (옵션이 켜져 있는 경우)
        if use_ocr_fallback and OCR_AVAILABLE:
            print("⚠️ 기본 추출 실패, OCR 백업 방법 시도 중...")
            ocr_result = self.extract_text_ocr(file_path)
            
            if ocr_result["success"]:
                ocr_result["file_info"] = validation
                # 양쪽 에러 정보 모두 포함
                ocr_result["basic_error"] = result["error"]
                return ocr_result
            else:
                # OCR도 실패한 경우 두 에러 모두 반환
                return {
                    "success": False, 
                    "text": "", 
                    "error": f"기본 추출 실패: {result['error']}, OCR 추출 실패: {ocr_result['error']}",
                    "method": "both_failed",
                    "file_info": validation
                }
        
        # OCR 백업 없이 기본 추출만 실패한 경우
        result["file_info"] = validation
        return result
    
    def _clean_text(self, text: str) -> str:
        """추출된 텍스트 정리"""
        if not text:
            return ""
        
        try:
            # UTF-8 인코딩 정규화
            text = text.encode('utf-8', errors='ignore').decode('utf-8')
            
            # 줄 단위로 처리
            lines = text.split('\n')
            cleaned_lines = []
            
            for line in lines:
                line = line.strip()
                
                # 너무 짧은 줄 제거 (1글자 이하)
                if len(line) <= 1:
                    continue
                
                # 반복되는 특수문자만 있는 줄 제거
                if line.replace('-', '').replace('_', '').replace('=', '').replace(' ', '') == '':
                    continue
                
                # 숫자나 특수문자만 있는 줄 제거 (페이지 번호 등)
                if line.replace(' ', '').replace('.', '').replace('-', '').isdigit():
                    continue
                
                cleaned_lines.append(line)
            
            # 연속된 빈 줄 하나로 합치기
            result = []
            prev_empty = False
            
            for line in cleaned_lines:
                if not line.strip():
                    if not prev_empty:
                        result.append('')
                    prev_empty = True
                else:
                    result.append(line)
                    prev_empty = False
            
            return '\n'.join(result)
            
        except Exception as e:
            print(f"⚠️ 텍스트 정리 중 오류: {str(e)}, 원본 반환")
            return text
    
    def process_pdf_file(self, file_path: str):
        """PDF 파일 처리 및 결과 표시"""
        print(f"\n🚀 PDF 파일 처리 시작: {os.path.basename(file_path)}")
        
        try:
            # PDF 텍스트 추출
            result = self.extract_text(file_path)
            
            if result['success']:
                text = result['text']
                file_size = result['file_info']['size']
                method = result['method']
                
                success_msg = f"""✅ PDF 텍스트 추출 성공!

📄 파일: {os.path.basename(file_path)}
📊 파일 크기: {file_size:,} bytes  
📝 추출된 텍스트: {len(text):,} 글자
🔧 추출 방법: {method}

📋 추출된 텍스트 (처음 300자):
{'-' * 40}
{text[:300]}
{('...' if len(text) > 300 else '')}
{'-' * 40}"""
                
                print(success_msg)
                
                # UI에서 결과 표시
                self.show_result_screen(file_path, text, file_size, method)
                
            else:
                error_msg = f"❌ PDF 텍스트 추출 실패\n\n에러: {result['error']}"
                print(error_msg)
                messagebox.showerror("추출 실패", error_msg)
                
        except Exception as e:
            error_msg = f"❌ 예상치 못한 오류가 발생했습니다: {str(e)}"
            print(error_msg)
            messagebox.showerror("오류", error_msg)
    
    def show_result_screen(self, file_path: str, extracted_text: str, file_size: int, method: str):
        """추출 결과 화면 표시"""
        # 기존 메인 카드 숨기기
        self.main_card.pack_forget()
        
        # 결과 화면 카드 생성
        self.result_card = ctk.CTkFrame(
            self.main_container,
            fg_color=self.colors['bg_card'],
            corner_radius=8,
            border_width=1,
            border_color=self.colors['gray_border']
        )
        self.result_card.pack(fill="both", expand=True, pady=(0, 20))
        
        # 결과 헤더
        header_frame = ctk.CTkFrame(
            self.result_card,
            fg_color="transparent",
            height=80
        )
        header_frame.pack(fill="x", padx=20, pady=(20, 0))
        header_frame.pack_propagate(False)
        
        # 성공 아이콘과 타이틀
        success_icon = ctk.CTkLabel(
            header_frame,
            text="✅",
            font=("Arial", 24),
            text_color=self.colors['text_primary']
        )
        success_icon.pack(side="left", padx=(0, 10))
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="PDF 텍스트 추출 완료",
            font=("Arial", 20, "bold"),
            text_color=self.colors['text_primary']
        )
        title_label.pack(side="left")
        
        # 파일 정보
        info_frame = ctk.CTkFrame(
            self.result_card,
            fg_color=self.colors['bg_secondary'],
            corner_radius=8,
            height=60
        )
        info_frame.pack(fill="x", padx=20, pady=10)
        info_frame.pack_propagate(False)
        
        info_content = ctk.CTkFrame(info_frame, fg_color="transparent")
        info_content.pack(fill="both", expand=True, padx=15, pady=10)
        
        # 파일 정보 텍스트들
        file_name = os.path.basename(file_path)
        info_labels = [
            f"📄 파일: {file_name}",
            f"📊 크기: {file_size:,} bytes ({file_size/1024/1024:.1f}MB)",
            f"📝 추출된 텍스트: {len(extracted_text):,} 글자",
            f"🔧 추출 방법: {method}"
        ]
        
        for i, info_text in enumerate(info_labels):
            info_label = ctk.CTkLabel(
                info_content,
                text=info_text,
                font=("Arial", 12),
                text_color=self.colors['text_primary'],
                anchor="w"
            )
            if i < 2:
                info_label.pack(side="left", expand=True, fill="x")
            else:
                info_label.pack(side="left", expand=True, fill="x", padx=(20, 0))
        
        # 버튼 영역
        button_frame = ctk.CTkFrame(
            self.result_card,
            fg_color="transparent"
        )
        button_frame.pack(fill="x", padx=20, pady=(0, 10))
        
        # 복사 버튼
        copy_btn = ctk.CTkButton(
            button_frame,
            text="📋 클립보드 복사",
            width=130,
            height=35,
            font=("Arial", 12, "bold"),
            fg_color=self.colors['accent_dark'],
            hover_color="#1a202c",
            command=lambda: self.copy_to_clipboard(extracted_text)
        )
        copy_btn.pack(side="left", padx=(0, 10))
        
        # 저장 버튼
        save_btn = ctk.CTkButton(
            button_frame,
            text="💾 파일로 저장",
            width=130,
            height=35,
            font=("Arial", 12, "bold"),
            fg_color=self.colors['accent_dark'],
            hover_color="#1a202c",
            command=lambda: self.save_text_to_file(extracted_text, file_name)
        )
        save_btn.pack(side="left", padx=(0, 10))
        
        # 새 파일 처리 버튼
        new_file_btn = ctk.CTkButton(
            button_frame,
            text="🔄 새 파일 처리",
            width=130,
            height=35,
            font=("Arial", 12),
            fg_color="transparent",
            text_color=self.colors['gray_text'],
            border_width=1,
            border_color=self.colors['gray_border'],
            hover_color=self.colors['bg_secondary'],
            command=self.reset_to_upload
        )
        new_file_btn.pack(side="right")
        
        # 텍스트 결과 영역
        text_frame = ctk.CTkFrame(
            self.result_card,
            fg_color="transparent"
        )
        text_frame.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        
        # 텍스트 라벨
        text_label = ctk.CTkLabel(
            text_frame,
            text="📃 추출된 텍스트:",
            font=("Arial", 14, "bold"),
            text_color=self.colors['text_primary'],
            anchor="w"
        )
        text_label.pack(fill="x", pady=(0, 10))
        
        # 텍스트 영역 (스크롤 가능)
        self.text_display = ctk.CTkTextbox(
            text_frame,
            font=("Arial", 12),
            fg_color=self.colors['bg_secondary'],
            text_color=self.colors['text_primary'],
            border_width=1,
            border_color=self.colors['gray_border'],
            corner_radius=8
        )
        self.text_display.pack(fill="both", expand=True)
        
        # 추출된 텍스트 삽입
        self.text_display.insert("1.0", extracted_text)
        self.text_display.configure(state="disabled")  # 읽기 전용으로 설정
    
    def copy_to_clipboard(self, text: str):
        """클립보드에 텍스트 복사"""
        try:
            self.clipboard_clear()
            self.clipboard_append(text)
            messagebox.showinfo("복사 완료", f"추출된 텍스트가 클립보드에 복사되었습니다.\n\n총 {len(text):,} 글자")
        except Exception as e:
            messagebox.showerror("복사 실패", f"클립보드 복사 중 오류가 발생했습니다:\n{str(e)}")
    
    def save_text_to_file(self, text: str, original_filename: str):
        """텍스트를 파일로 저장"""
        # 기본 파일명 생성 (원본 파일명에서 확장자를 .txt로 변경)
        default_name = os.path.splitext(original_filename)[0] + "_extracted.txt"
        
        file_path = filedialog.asksaveasfilename(
            title="텍스트 파일로 저장",
            initialfile=default_name,
            defaultextension=".txt",
            filetypes=[
                ("텍스트 파일", "*.txt"),
                ("마크다운 파일", "*.md"),
                ("모든 파일", "*.*")
            ]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(text)
                
                messagebox.showinfo(
                    "저장 완료", 
                    f"텍스트가 성공적으로 저장되었습니다!\n\n파일: {os.path.basename(file_path)}\n경로: {file_path}\n크기: {len(text):,} 글자"
                )
                print(f"💾 파일 저장 완료: {file_path}")
                
            except Exception as e:
                error_msg = f"파일 저장 중 오류가 발생했습니다:\n{str(e)}"
                messagebox.showerror("저장 실패", error_msg)
                print(f"❌ 저장 실패: {error_msg}")
    
    def reset_to_upload(self):
        """업로드 화면으로 돌아가기"""
        # 결과 카드 제거
        if hasattr(self, 'result_card'):
            self.result_card.destroy()
        
        # 선택된 파일 초기화
        self.selected_file = None
        
        # 메인 카드 다시 표시
        self.setup_main_card()
        
        print("🔄 업로드 화면으로 돌아갑니다.")

if __name__ == "__main__":
    # 실행 전 라이브러리 상태 확인
    print("🔍 PDF 텍스트 추출기 시작")
    print(f"📦 pdfminer.six: {'✅ 사용 가능' if PDF_MINER_AVAILABLE else '❌ 설치 필요'}")
    print(f"🔍 ocrmypdf: {'✅ 사용 가능' if OCR_AVAILABLE else '❌ 설치 필요'}")
    
    if not PDF_MINER_AVAILABLE:
        print("\n⚠️ 경고: pdfminer.six가 설치되지 않았습니다.")
        print("📌 해결 방법:")
        print("   1. 터미널에서: cd my_python_app")
        print("   2. 가상환경 활성화: source .venv/bin/activate")  
        print("   3. 앱 실행: python src/main.py")
    
    app = PDFSummarizerApp()
    app.mainloop()
