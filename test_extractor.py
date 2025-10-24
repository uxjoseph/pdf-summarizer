#!/usr/bin/env python3
"""
PDF 텍스트 추출기 테스트 스크립트
"""

import os
import sys
import json
from datetime import datetime

# 현재 디렉토리를 경로에 추가
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.pdf_extractor import PDFTextExtractor

def test_single_file(extractor, file_path, description):
    """단일 파일 테스트"""
    print(f"\n{'='*60}")
    print(f"테스트: {description}")
    print(f"파일: {os.path.basename(file_path)}")
    print('='*60)
    
    if not os.path.exists(file_path):
        print(f"❌ 파일이 존재하지 않습니다: {file_path}")
        return None
    
    # 텍스트 추출
    result = extractor.extract_text(file_path)
    
    print(f"🔍 결과: {'✅ 성공' if result['success'] else '❌ 실패'}")
    print(f"📊 추출 방법: {result['method']}")
    
    if result['success']:
        text = result['text']
        file_size = result['file_info']['size']
        
        print(f"📄 파일 크기: {file_size:,} bytes")
        print(f"📝 추출된 텍스트 길이: {len(text):,} 글자")
        print(f"📏 줄 수: {len(text.split(chr(10)))} 줄")
        
        # 텍스트 샘플 출력
        print(f"\n📋 추출된 텍스트 샘플 (처음 300자):")
        print("-" * 40)
        sample_text = text[:300].replace('\n', '\\n')
        print(f'"{sample_text}"')
        if len(text) > 300:
            print("... (생략) ...")
        print("-" * 40)
        
        return {
            "success": True,
            "file": os.path.basename(file_path),
            "file_size": file_size,
            "text_length": len(text),
            "line_count": len(text.split('\n')),
            "method": result['method'],
            "sample": text[:300],
            "error": None
        }
    else:
        print(f"❌ 에러: {result['error']}")
        return {
            "success": False,
            "file": os.path.basename(file_path),
            "error": result['error'],
            "method": result['method']
        }

def test_multiple_files(extractor, file_paths):
    """다중 파일 일괄 테스트"""
    print(f"\n{'='*60}")
    print("다중 파일 일괄 처리 테스트")
    print('='*60)
    
    results = extractor.extract_text_from_multiple_files(file_paths)
    
    success_count = sum(1 for result in results.values() if result['success'])
    total_count = len(results)
    
    print(f"📊 전체 결과: {success_count}/{total_count} 파일 처리 성공")
    
    batch_results = []
    for file_path, result in results.items():
        file_name = os.path.basename(file_path)
        if result['success']:
            print(f"✅ {file_name}: {len(result['text']):,} 글자 추출")
            batch_results.append({
                "file": file_name,
                "success": True,
                "text_length": len(result['text']),
                "method": result['method']
            })
        else:
            print(f"❌ {file_name}: {result['error']}")
            batch_results.append({
                "file": file_name,
                "success": False,
                "error": result['error'],
                "method": result['method']
            })
    
    return batch_results

def run_comprehensive_test():
    """종합 테스트 실행"""
    print("🚀 PDF 텍스트 추출기 종합 테스트 시작")
    print(f"⏰ 테스트 시작 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 추출기 초기화
    extractor = PDFTextExtractor("prevention.md")
    
    test_results = {
        "timestamp": datetime.now().isoformat(),
        "individual_tests": [],
        "batch_test": [],
        "summary": {}
    }
    
    # 개별 파일 테스트
    test_files = [
        ("test_single_page.pdf", "단일 페이지 PDF 테스트"),
        ("test_multi_page.pdf", "다중 페이지 PDF 테스트")
    ]
    
    for file_name, description in test_files:
        result = test_single_file(extractor, file_name, description)
        if result:
            test_results["individual_tests"].append(result)
    
    # 일괄 처리 테스트
    all_files = [file_name for file_name, _ in test_files if os.path.exists(file_name)]
    if all_files:
        batch_results = test_multiple_files(extractor, all_files)
        test_results["batch_test"] = batch_results
    
    # 결과 요약
    individual_success = sum(1 for result in test_results["individual_tests"] if result['success'])
    individual_total = len(test_results["individual_tests"])
    batch_success = sum(1 for result in test_results["batch_test"] if result['success'])
    batch_total = len(test_results["batch_test"])
    
    test_results["summary"] = {
        "individual_test": f"{individual_success}/{individual_total}",
        "batch_test": f"{batch_success}/{batch_total}",
        "overall_success_rate": f"{(individual_success + batch_success) / max(1, individual_total + batch_total) * 100:.1f}%"
    }
    
    # 최종 결과 출력
    print(f"\n{'='*60}")
    print("🎯 최종 테스트 결과")
    print('='*60)
    print(f"📋 개별 테스트: {test_results['summary']['individual_test']} 성공")
    print(f"📦 일괄 테스트: {test_results['summary']['batch_test']} 성공")
    print(f"🏆 전체 성공률: {test_results['summary']['overall_success_rate']}")
    
    # 테스트 결과 JSON 파일로 저장
    with open('test_results.json', 'w', encoding='utf-8') as f:
        json.dump(test_results, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 상세 테스트 결과가 'test_results.json'에 저장되었습니다.")
    print(f"⏰ 테스트 완료 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    return test_results

if __name__ == "__main__":
    try:
        results = run_comprehensive_test()
        
        # 에러가 발생한 경우 prevention.md 확인 안내
        has_errors = any(not result['success'] for result in results['individual_tests'])
        if has_errors:
            print(f"\n⚠️  일부 테스트에서 에러가 발생했습니다.")
            print(f"📋 에러 로그는 'prevention.md' 파일에서 확인할 수 있습니다.")
        
        print(f"\n✅ 전체 테스트가 완료되었습니다!")
        
    except Exception as e:
        print(f"\n❌ 테스트 중 예외 발생: {str(e)}")
        import traceback
        traceback.print_exc()
