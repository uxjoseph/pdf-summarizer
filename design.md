<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PDF 연구 요약기</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            font-size: 14px;
            background: linear-gradient(135deg, #eff6ff 0%, #e0e7ff 100%);
            min-height: 100vh;
            padding: 1rem;
        }

        .container {
            max-width: 56rem;
            margin: 0 auto;
        }

        .header {
            text-align: center;
            padding: 2rem 0;
        }

        .app-icon-wrapper {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 0.75rem;
            margin-bottom: 1rem;
        }

        .app-icon {
            width: 3rem;
            height: 3rem;
            background: #2563eb;
            border-radius: 0.75rem;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 1.5rem;
        }

        .app-title {
            font-size: 1.875rem;
            font-weight: 500;
            color: #111827;
            margin: 0;
        }

        .app-description {
            color: #4b5563;
            max-width: 32rem;
            margin: 0 auto;
            line-height: 1.5;
        }

        .main-card {
            background: rgba(255, 255, 255, 0.8);
            backdrop-filter: blur(12px);
            border-radius: 0.75rem;
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
            padding: 2rem;
            margin-bottom: 1.5rem;
        }

        .upload-area {
            border: 2px dashed #d1d5db;
            border-radius: 0.75rem;
            padding: 3rem;
            text-align: center;
            transition: all 0.2s;
            cursor: pointer;
        }

        .upload-area:hover {
            border-color: #9ca3af;
        }

        .upload-area.active {
            border-color: #3b82f6;
            background-color: #eff6ff;
        }

        .upload-icon-wrapper {
            width: 6rem;
            height: 6rem;
            margin: 0 auto 1rem;
            background: #dbeafe;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #2563eb;
            font-size: 3rem;
        }

        .upload-title {
            font-size: 1.25rem;
            color: #111827;
            margin-bottom: 0.5rem;
            font-weight: 500;
        }

        .upload-subtitle {
            color: #4b5563;
            margin-bottom: 1rem;
        }

        .file-badge {
            display: inline-block;
            background: #f3f4f6;
            color: #374151;
            padding: 0.25rem 0.75rem;
            border-radius: 0.375rem;
            font-size: 0.875rem;
        }

        .file-info {
            display: flex;
            align-items: center;
            gap: 1rem;
            padding: 1rem;
            background: #f9fafb;
            border-radius: 0.5rem;
            margin-bottom: 1.5rem;
        }

        .file-icon {
            width: 2rem;
            height: 2rem;
            color: #2563eb;
            font-size: 2rem;
        }

        .file-details {
            flex: 1;
        }

        .file-name {
            color: #111827;
            font-weight: 500;
            margin-bottom: 0.25rem;
        }

        .file-size {
            color: #6b7280;
            font-size: 0.875rem;
        }

        .form-group {
            margin-bottom: 1rem;
        }

        .form-label {
            display: block;
            color: #374151;
            font-weight: 500;
            margin-bottom: 0.5rem;
        }

        .select-wrapper {
            position: relative;
        }

        .select {
            width: 100%;
            padding: 0.75rem 1rem;
            border: 1px solid #d1d5db;
            border-radius: 0.375rem;
            background: white;
            font-size: 1rem;
            appearance: none;
            background-image: url("data:image/svg+xml,%3csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 20 20'%3e%3cpath stroke='%236b7280' stroke-linecap='round' stroke-linejoin='round' stroke-width='1.5' d='m6 8 4 4 4-4'/%3e%3c/svg%3e");
            background-position: right 0.5rem center;
            background-repeat: no-repeat;
            background-size: 1.5rem 1.5rem;
            padding-right: 2.5rem;
        }

        .btn {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 0.5rem;
            padding: 0.75rem 1.5rem;
            border: none;
            border-radius: 0.375rem;
            font-size: 1rem;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.2s;
            text-decoration: none;
        }

        .btn-primary {
            background: #2563eb;
            color: white;
            height: 3rem;
        }

        .btn-primary:hover {
            background: #1d4ed8;
        }

        .btn-secondary {
            background: white;
            color: #374151;
            border: 1px solid #d1d5db;
        }

        .btn-secondary:hover {
            background: #f9fafb;
        }

        .btn-full {
            width: 100%;
        }

        .progress-container {
            text-align: center;
            padding: 1rem 0;
        }

        .progress-status {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 0.5rem;
            margin-bottom: 0.5rem;
            color: #374151;
        }

        .progress-bar {
            width: 100%;
            height: 0.5rem;
            background: #e5e7eb;
            border-radius: 0.25rem;
            overflow: hidden;
            margin-bottom: 0.5rem;
        }

        .progress-fill {
            height: 100%;
            background: #3b82f6;
            border-radius: 0.25rem;
            transition: width 0.3s ease;
        }

        .progress-text {
            color: #6b7280;
            font-size: 0.875rem;
        }

        .result-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 1rem;
        }

        .result-title {
            font-size: 1.125rem;
            color: #111827;
            font-weight: 500;
        }

        .btn-group {
            display: flex;
            gap: 0.5rem;
        }

        .btn-sm {
            padding: 0.5rem 1rem;
            font-size: 0.875rem;
        }

        .result-textarea {
            width: 100%;
            min-height: 12.5rem;
            padding: 0.75rem;
            border: 1px solid #d1d5db;
            border-radius: 0.375rem;
            background: #f9fafb;
            font-family: inherit;
            font-size: 1rem;
            line-height: 1.5;
            resize: none;
            margin-bottom: 1rem;
        }

        .footer {
            text-align: center;
            color: #6b7280;
            font-size: 0.875rem;
        }

        .hidden {
            display: none;
        }

        .spinning {
            animation: spin 1s linear infinite;
        }

        @keyframes spin {
            from { transform: rotate(0deg); }
            to { transform: rotate(360deg); }
        }

        /* Icons using Unicode symbols */
        .icon-sparkles:before { content: "✨"; }
        .icon-upload:before { content: "📤"; }
        .icon-file:before { content: "📄"; }
        .icon-copy:before { content: "📋"; }
        .icon-download:before { content: "💾"; }
        .icon-clock:before { content: "⏰"; }

        @media (max-width: 768px) {
            .container {
                padding: 0;
            }
            
            .header {
                padding: 1rem 0;
            }
            
            .main-card {
                padding: 1.5rem;
            }
            
            .upload-area {
                padding: 2rem 1rem;
            }
            
            .btn-group {
                flex-direction: column;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- Header -->
        <div class="header">
            <div class="app-icon-wrapper">
                <div class="app-icon">
                    <span class="icon-sparkles"></span>
                </div>
                <h1 class="app-title">PDF 연구 요약기</h1>
            </div>
            <p class="app-description">
                실험 보고서와 논문 PDF를 빠르게 요약하여 핵심 정보를 즉시 파악하세요. 
                간단한 드래그 앤 드롭으로 시작할 수 있습니다.
            </p>
        </div>

        <!-- Main Card -->
        <div class="main-card">
            <!-- File Upload Area -->
            <div id="uploadArea" class="upload-area">
                <input type="file" id="fileInput" accept=".pdf" style="display: none;">
                <div class="upload-icon-wrapper">
                    <span class="icon-upload"></span>
                </div>
                <h3 class="upload-title">PDF 파일을 여기에 드롭하세요</h3>
                <p class="upload-subtitle">또는 클릭하여 파일을 선택하세요</p>
                <span class="file-badge">최대 20MB · PDF 형식만 지원</span>
            </div>

            <!-- File Info -->
            <div id="fileInfo" class="file-info hidden">
                <span class="file-icon icon-file"></span>
                <div class="file-details">
                    <div class="file-name" id="fileName"></div>
                    <div class="file-size" id="fileSize"></div>
                </div>
                <button class="btn btn-secondary btn-sm" onclick="resetApp()">새 파일</button>
            </div>

            <!-- Summary Options -->
            <div id="summaryOptions" class="hidden">
                <div class="form-group">
                    <label class="form-label" for="summaryLength">요약 길이</label>
                    <div class="select-wrapper">
                        <select id="summaryLength" class="select">
                            <option value="short">짧게 (2-3 문장)</option>
                            <option value="medium" selected>보통 (1-2 문단)</option>
                            <option value="long">자세히 (3-4 문단)</option>
                        </select>
                    </div>
                </div>
                <button class="btn btn-primary btn-full" onclick="startProcessing()">
                    <span class="icon-sparkles"></span>
                    요약 생성하기
                </button>
            </div>

            <!-- Processing State -->
            <div id="processingState" class="progress-container hidden">
                <div class="progress-status">
                    <span class="icon-clock spinning"></span>
                    <span id="processingStep">처리 중...</span>
                </div>
                <div class="progress-bar">
                    <div id="progressFill" class="progress-fill" style="width: 0%"></div>
                </div>
                <p class="progress-text"><span id="progressText">0</span>% 완료</p>
            </div>

            <!-- Summary Result -->
            <div id="summaryResult" class="hidden">
                <div class="result-header">
                    <h3 class="result-title">요약 결과</h3>
                    <div class="btn-group">
                        <button class="btn btn-secondary btn-sm" onclick="copyToClipboard()">
                            <span class="icon-copy"></span>
                            복사
                        </button>
                        <button class="btn btn-secondary btn-sm" onclick="downloadSummary()">
                            <span class="icon-download"></span>
                            저장
                        </button>
                    </div>
                </div>
                <textarea id="summaryText" class="result-textarea" readonly></textarea>
                <button class="btn btn-secondary btn-full" onclick="resetApp()">
                    새로운 PDF 요약하기
                </button>
            </div>
        </div>

        <!-- Footer -->
        <div class="footer">
            <p>개인정보는 수집되지 않으며, 모든 처리는 안전하게 이루어집니다.</p>
        </div>
    </div>

    <script>
        let uploadedFile = null;

        // Elements
        const uploadArea = document.getElementById('uploadArea');
        const fileInput = document.getElementById('fileInput');
        const fileInfo = document.getElementById('fileInfo');
        const fileName = document.getElementById('fileName');
        const fileSize = document.getElementById('fileSize');
        const summaryOptions = document.getElementById('summaryOptions');
        const summaryLength = document.getElementById('summaryLength');
        const processingState = document.getElementById('processingState');
        const processingStep = document.getElementById('processingStep');
        const progressFill = document.getElementById('progressFill');
        const progressText = document.getElementById('progressText');
        const summaryResult = document.getElementById('summaryResult');
        const summaryText = document.getElementById('summaryText');

        // Event Listeners
        uploadArea.addEventListener('click', () => fileInput.click());
        uploadArea.addEventListener('dragover', handleDragOver);
        uploadArea.addEventListener('dragenter', handleDragEnter);
        uploadArea.addEventListener('dragleave', handleDragLeave);
        uploadArea.addEventListener('drop', handleDrop);
        fileInput.addEventListener('change', handleFileSelect);

        function handleDragOver(e) {
            e.preventDefault();
            uploadArea.classList.add('active');
        }

        function handleDragEnter(e) {
            e.preventDefault();
            uploadArea.classList.add('active');
        }

        function handleDragLeave(e) {
            e.preventDefault();
            if (!uploadArea.contains(e.relatedTarget)) {
                uploadArea.classList.remove('active');
            }
        }

        function handleDrop(e) {
            e.preventDefault();
            uploadArea.classList.remove('active');
            
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                handleFile(files[0]);
            }
        }

        function handleFileSelect(e) {
            if (e.target.files.length > 0) {
                handleFile(e.target.files[0]);
            }
        }

        function handleFile(file) {
            if (file.type !== 'application/pdf') {
                alert('PDF 파일만 업로드 가능합니다.');
                return;
            }

            if (file.size > 20 * 1024 * 1024) {
                alert('파일 크기는 20MB 이하여야 합니다.');
                return;
            }

            uploadedFile = file;
            fileName.textContent = file.name;
            fileSize.textContent = formatFileSize(file.size);

            uploadArea.classList.add('hidden');
            fileInfo.classList.remove('hidden');
            summaryOptions.classList.remove('hidden');

            showToast('PDF 파일이 업로드되었습니다.');
        }

        function formatFileSize(bytes) {
            if (bytes === 0) return '0 Bytes';
            const k = 1024;
            const sizes = ['Bytes', 'KB', 'MB'];
            const i = Math.floor(Math.log(bytes) / Math.log(k));
            return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
        }

        async function startProcessing() {
            summaryOptions.classList.add('hidden');
            processingState.classList.remove('hidden');

            const steps = [
                { step: 'PDF 텍스트 추출 중...', duration: 2000, progress: 25 },
                { step: '문서 구조 분석 중...', duration: 1500, progress: 50 },
                { step: 'AI 요약 생성 중...', duration: 3000, progress: 85 },
                { step: '요약 완료', duration: 500, progress: 100 }
            ];

            let currentProgress = 0;

            for (const { step, duration, progress: targetProgress } of steps) {
                processingStep.textContent = step;
                
                const startTime = Date.now();
                const startProgress = currentProgress;
                
                while (Date.now() - startTime < duration) {
                    const elapsed = Date.now() - startTime;
                    currentProgress = startProgress + (targetProgress - startProgress) * (elapsed / duration);
                    updateProgress(Math.min(currentProgress, targetProgress));
                    await new Promise(resolve => setTimeout(resolve, 50));
                }
                
                updateProgress(targetProgress);
                currentProgress = targetProgress;
                await new Promise(resolve => setTimeout(resolve, 200));
            }

            // Mock summary results
            const mockSummaries = {
                short: "이 연구는 새로운 화학 합성 방법을 제시하며, 기존 방법 대비 30% 높은 수율을 달성했습니다. 실험은 3개월간 진행되었으며, 총 50개 샘플을 분석했습니다.",
                medium: "이 연구는 새로운 화학 합성 방법을 제시하며, 기존 방법 대비 30% 높은 수율을 달성했습니다. 실험은 3개월간 진행되었으며, 총 50개 샘플을 분석했습니다.\n\n주요 발견사항:\n- 온도 조건 최적화로 반응 시간 50% 단축\n- 새로운 촉매 사용으로 부산물 생성 최소화\n- 환경친화적 용매 적용으로 지속가능성 향상\n\n결론적으로, 이 연구는 화학 산업의 효율성과 지속가능성을 동시에 개선할 수 있는 혁신적인 방법을 제시합니다.",
                long: "이 연구는 새로운 화학 합성 방법을 제시하며, 기존 방법 대비 30% 높은 수율을 달성했습니다. 실험은 3개월간 진행되었으며, 총 50개 샘플을 분석했습니다.\n\n연구 배경:\n기존 화학 합성 공정의 한계점을 극복하기 위해 새로운 접근법이 필요했습니다. 특히 에너지 효율성과 환경 영향을 고려한 지속가능한 합성 방법의 개발이 시급했습니다.\n\n실험 방법:\n- 다양한 온도 조건에서의 반응성 테스트\n- 새로운 촉매 시스템의 효과 검증\n- 환경친화적 용매의 적용 가능성 평가\n\n주요 결과:\n- 온도 조건 최적화로 반응 시간 50% 단축\n- 새로운 촉매 사용으로 부산물 생성 최소화\n- 환경친화적 용매 적용으로 지속가능성 향상\n- 경제성 분석 결과 생산 비용 20% 절감 가능\n\n결론:\n이 연구는 화학 산업의 효율성과 지속가능성을 동시에 개선할 수 있는 혁신적인 방법을 제시합니다. 향후 산업 적용을 위한 추가 연구가 필요합니다."
            };

            summaryText.value = mockSummaries[summaryLength.value];
            processingState.classList.add('hidden');
            summaryResult.classList.remove('hidden');
            showToast('요약이 완료되었습니다!');
        }

        function updateProgress(progress) {
            progressFill.style.width = progress + '%';
            progressText.textContent = Math.round(progress);
        }

        function copyToClipboard() {
            navigator.clipboard.writeText(summaryText.value).then(() => {
                showToast('클립보드에 복사되었습니다!');
            }).catch(() => {
                // Fallback for older browsers
                summaryText.select();
                document.execCommand('copy');
                showToast('클립보드에 복사되었습니다!');
            });
        }

        function downloadSummary() {
            const blob = new Blob([summaryText.value], { type: 'text/plain;charset=utf-8' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `${uploadedFile.name.replace('.pdf', '')}_요약.txt`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
            showToast('요약 파일이 다운로드되었습니다!');
        }

        function resetApp() {
            uploadedFile = null;
            fileInput.value = '';
            
            uploadArea.classList.remove('hidden');
            fileInfo.classList.add('hidden');
            summaryOptions.classList.add('hidden');
            processingState.classList.add('hidden');
            summaryResult.classList.add('hidden');
            
            updateProgress(0);
            summaryText.value = '';
            summaryLength.value = 'medium';
        }

        function showToast(message) {
            // Simple toast implementation
            const toast = document.createElement('div');
            toast.style.cssText = `
                position: fixed;
                top: 20px;
                right: 20px;
                background: #111827;
                color: white;
                padding: 12px 16px;
                border-radius: 6px;
                font-size: 14px;
                z-index: 1000;
                animation: slideIn 0.3s ease;
            `;
            toast.textContent = message;
            document.body.appendChild(toast);

            // Add animation
            const style = document.createElement('style');
            style.textContent = `
                @keyframes slideIn {
                    from { transform: translateX(100%); opacity: 0; }
                    to { transform: translateX(0); opacity: 1; }
                }
            `;
            document.head.appendChild(style);

            setTimeout(() => {
                toast.remove();
                style.remove();
            }, 3000);
        }
    </script>
</body>
</html>
