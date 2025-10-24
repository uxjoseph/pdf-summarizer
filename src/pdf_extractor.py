#!/usr/bin/env python3
"""
PDF 텍스트 추출 모듈
- 단일/다중 페이지 PDF에서 텍스트 추출
- OCR 기능 포함 (스캔된 이미지 PDF 대응)
- 에러 방지 시스템 적용
"""

import os
import logging
from pathlib import Path
from typing import Optional, Dict, List
import tempfile
import subprocess

# PDF 텍스트 추출 라이브러리
from pdfminer.high_level import extract_text
from pdfminer.pdfparser import PDFSyntaxError
import ocrmypdf

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class PDFTextExtractor:
    """PDF 텍스트 추출기"""
    
    def __init__(self, prevention_file: str = "prevention.md"):
        """
        초기화
        
        Args:
            prevention_file: 에러 방지 규칙을 기록할 파일 경로
        """
        self.prevention_file = prevention_file
        self.max_file_size = 20 * 1024 * 1024  # 20MB 제한
        self.ocr_timeout = 60  # OCR 타임아웃 60초
    
    def validate_file(self, file_path: str) -> Dict[str, any]:
        """
        PDF 파일 유효성 검증
        
        Args:
            file_path: PDF 파일 경로
            
        Returns:
            검증 결과 딕셔너리 (valid: bool, error: str, size: int)
        """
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
            
            logger.info(f"파일 유효성 검증 완료: {file_path} ({file_size:,} bytes)")
            return {"valid": True, "error": None, "size": file_size}
            
        except Exception as e:
            error_msg = f"파일 검증 중 오류 발생: {str(e)}"
            self._log_error(error_msg)
            return {"valid": False, "error": error_msg, "size": 0}
    
    def extract_text_basic(self, file_path: str) -> Dict[str, any]:
        """
        기본 PDF 텍스트 추출 (pdfminer.six 사용)
        
        Args:
            file_path: PDF 파일 경로
            
        Returns:
            추출 결과 딕셔너리 (success: bool, text: str, error: str, method: str)
        """
        try:
            logger.info(f"기본 텍스트 추출 시작: {file_path}")
            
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
            
            logger.info(f"기본 텍스트 추출 완료: {len(cleaned_text):,} 글자")
            return {
                "success": True, 
                "text": cleaned_text, 
                "error": None,
                "method": "pdfminer"
            }
            
        except PDFSyntaxError as e:
            error_msg = f"손상된 PDF 파일: {str(e)}"
            self._log_error(error_msg)
            return {"success": False, "text": "", "error": error_msg, "method": "pdfminer"}
            
        except Exception as e:
            error_msg = f"기본 텍스트 추출 실패: {str(e)}"
            self._log_error(error_msg)
            return {"success": False, "text": "", "error": error_msg, "method": "pdfminer"}
    
    def extract_text_ocr(self, file_path: str) -> Dict[str, any]:
        """
        OCR을 사용한 PDF 텍스트 추출 (스캔된 이미지 PDF 대응)
        
        Args:
            file_path: PDF 파일 경로
            
        Returns:
            추출 결과 딕셔너리 (success: bool, text: str, error: str, method: str)
        """
        try:
            logger.info(f"OCR 텍스트 추출 시작: {file_path}")
            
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
                
                logger.info(f"OCR 텍스트 추출 완료: {len(cleaned_text):,} 글자")
                return {
                    "success": True, 
                    "text": cleaned_text, 
                    "error": None,
                    "method": "ocr"
                }
                
            finally:
                # 임시 파일 정리
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
                    
        except subprocess.TimeoutExpired:
            error_msg = f"OCR 처리 시간 초과 ({self.ocr_timeout}초)"
            self._log_error(error_msg)
            return {"success": False, "text": "", "error": error_msg, "method": "ocr"}
            
        except Exception as e:
            error_msg = f"OCR 텍스트 추출 실패: {str(e)}"
            self._log_error(error_msg)
            return {"success": False, "text": "", "error": error_msg, "method": "ocr"}
    
    def extract_text(self, file_path: str, use_ocr_fallback: bool = True) -> Dict[str, any]:
        """
        PDF에서 텍스트 추출 (기본 방법 + OCR 백업)
        
        Args:
            file_path: PDF 파일 경로
            use_ocr_fallback: 기본 추출 실패 시 OCR 사용 여부
            
        Returns:
            추출 결과 딕셔너리 (success: bool, text: str, error: str, method: str, file_info: dict)
        """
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
        if use_ocr_fallback:
            logger.info("기본 추출 실패, OCR 백업 방법 시도 중...")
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
    
    def extract_text_from_multiple_files(self, file_paths: List[str]) -> Dict[str, Dict[str, any]]:
        """
        여러 PDF 파일에서 텍스트 일괄 추출
        
        Args:
            file_paths: PDF 파일 경로 목록
            
        Returns:
            파일별 추출 결과 딕셔너리
        """
        results = {}
        
        for i, file_path in enumerate(file_paths, 1):
            logger.info(f"파일 {i}/{len(file_paths)} 처리 중: {os.path.basename(file_path)}")
            
            try:
                result = self.extract_text(file_path)
                results[file_path] = result
                
            except Exception as e:
                error_msg = f"파일 처리 중 예외 발생: {str(e)}"
                self._log_error(error_msg)
                results[file_path] = {
                    "success": False,
                    "text": "",
                    "error": error_msg,
                    "method": "exception",
                    "file_info": {"valid": False, "error": error_msg, "size": 0}
                }
        
        return results
    
    def _clean_text(self, text: str) -> str:
        """
        추출된 텍스트 정리
        
        Args:
            text: 원본 텍스트
            
        Returns:
            정리된 텍스트
        """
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
            logger.warning(f"텍스트 정리 중 오류: {str(e)}, 원본 반환")
            return text
    
    def _log_error(self, error_msg: str) -> None:
        """
        에러를 로그에 기록하고 prevention.md에 추가
        
        Args:
            error_msg: 에러 메시지
        """
        logger.error(error_msg)
        
        try:
            # prevention.md 파일에 에러 로그 추가
            if os.path.exists(self.prevention_file):
                with open(self.prevention_file, 'a', encoding='utf-8') as f:
                    f.write(f"\n### 에러 발생: {error_msg}\n")
                    f.write(f"- **발생 시간**: {logging.Formatter().formatTime(logging.LogRecord('', 0, '', 0, '', (), None))}\n")
                    f.write(f"- **에러 내용**: {error_msg}\n")
                    f.write(f"- **대응 방안**: 해당 에러 패턴에 대한 예외 처리 강화\n\n")
                    
        except Exception:
            # prevention.md 기록 실패해도 메인 기능에는 영향 없음
            pass


def main():
    """테스트용 메인 함수"""
    extractor = PDFTextExtractor()
    
    print("=== PDF 텍스트 추출기 테스트 ===")
    print("테스트할 PDF 파일 경로를 입력하세요:")
    
    file_path = input().strip()
    
    if not file_path:
        print("파일 경로가 입력되지 않았습니다.")
        return
    
    print(f"\n파일 처리 중: {file_path}")
    print("-" * 50)
    
    result = extractor.extract_text(file_path)
    
    print(f"처리 결과: {'성공' if result['success'] else '실패'}")
    print(f"추출 방법: {result['method']}")
    
    if result['success']:
        text = result['text']
        print(f"추출된 텍스트 길이: {len(text):,} 글자")
        print(f"파일 크기: {result['file_info']['size']:,} bytes")
        print("\n=== 추출된 텍스트 (처음 500자) ===")
        print(text[:500])
        if len(text) > 500:
            print("... (생략) ...")
    else:
        print(f"에러: {result['error']}")
    
    print("\n" + "=" * 50)


if __name__ == "__main__":
    main()
