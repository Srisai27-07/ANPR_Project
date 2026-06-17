document.addEventListener('DOMContentLoaded', () => {
    const fileInput = document.getElementById('file-input');
    const uploadPreview = document.getElementById('upload-preview');
    const imgDegraded = document.getElementById('img-degraded');
    const btnEnhance = document.getElementById('btn-enhance');
    
    const processingStatus = document.getElementById('processing-status');
    const progressBar = document.getElementById('progress-bar');
    const progressText = document.getElementById('progress-text');
    const statusMessage = document.getElementById('status-message');
    
    const resultsSection = document.getElementById('results-section');
    const imgEnhanced = document.getElementById('img-enhanced');
    const ocrResultText = document.getElementById('ocr-result-text');
    const confidenceBadge = document.getElementById('confidence-badge');
    const dbStatusBadge = document.getElementById('db-status-badge');
    const dbOwner = document.getElementById('db-owner');
    const dbModel = document.getElementById('db-model');
    const dbAlert = document.getElementById('db-alert');
    const dbAlertText = document.getElementById('db-alert-text');

    const uploadBox = document.getElementById('upload-box');

    // Make the entire box clickable
    uploadBox.addEventListener('click', (e) => {
        if (e.target !== fileInput && e.target.tagName !== 'LABEL') {
            fileInput.click();
        }
    });

    // Drag and drop support
    uploadBox.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadBox.classList.add('border-primary', 'bg-surface-container');
    });

    uploadBox.addEventListener('dragleave', (e) => {
        e.preventDefault();
        uploadBox.classList.remove('border-primary', 'bg-surface-container');
    });

    uploadBox.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadBox.classList.remove('border-primary', 'bg-surface-container');
        if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
            fileInput.files = e.dataTransfer.files;
            fileInput.dispatchEvent(new Event('change'));
        }
    });

    // Handle File Upload
    fileInput.addEventListener('change', async () => {
        if (!fileInput.files.length) return;
        
        const file = fileInput.files[0];
        const formData = new FormData();
        formData.append('image', file);

        // Reset the file input so the same file can be selected again
        fileInput.value = '';

        try {
            const response = await fetch('/api/upload_image', { method: 'POST', body: formData });
            const data = await response.json();
            
            if (data.error) throw new Error(data.error);
            
            imgDegraded.src = data.degraded_url;
            uploadPreview.classList.remove('hidden');
            uploadPreview.classList.add('flex');
            
            // If there's an ongoing process, we should reset the view
            processingStatus.classList.add('hidden');
            resultsSection.style.display = 'none';
            btnEnhance.disabled = false;
            btnEnhance.textContent = 'Start Enhancement';
        } catch (error) {
            alert('Upload error: ' + error.message);
        }
    });

    // Handle Enhance & Verify Pipeline
    btnEnhance.addEventListener('click', async () => {
        btnEnhance.disabled = true;
        btnEnhance.textContent = 'Processing...';
        processingStatus.classList.remove('hidden');
        resultsSection.style.display = 'none';
        
        // Simulate progress while waiting
        let progress = 0;
        const progressInterval = setInterval(() => {
            progress += Math.random() * 15;
            if (progress > 85) progress = 85;
            updateProgress(progress, 'Running Neural Filters...');
        }, 300);

        try {
            // 1. Enhance
            const enhanceRes = await fetch('/api/enhance_image', { method: 'POST' });
            const enhanceData = await enhanceRes.json();
            if (enhanceData.error) throw new Error(enhanceData.error);
            imgEnhanced.src = enhanceData.enhanced_url;

            // 2. Verify
            updateProgress(90, 'Extracting Alphanumeric Data...');
            const verifyRes = await fetch('/api/verify_image', { method: 'POST' });
            const verifyData = await verifyRes.json();
            if (verifyData.error) throw new Error(verifyData.error);

            clearInterval(progressInterval);
            updateProgress(100, 'Verification Complete');
            
            setTimeout(() => {
                processingStatus.classList.add('hidden');
                resultsSection.style.display = 'flex';
                displayResults(verifyData);
            }, 500);

        } catch (error) {
            clearInterval(progressInterval);
            alert('Pipeline error: ' + error.message);
            processingStatus.classList.add('hidden');
            btnEnhance.disabled = false;
            btnEnhance.textContent = 'Start Enhancement';
        }
    });

    function updateProgress(percent, text) {
        progressBar.style.width = `${percent}%`;
        progressText.textContent = `${Math.round(percent)}%`;
        statusMessage.textContent = text;
    }

    function displayResults(data) {
        // Set OCR text
        ocrResultText.textContent = data.plate_text || "UNREADABLE";
        
        // Set Confidence
        confidenceBadge.textContent = `${Math.round(data.confidence || 0)}% CONFIDENCE`;
        if (data.confidence > 80) {
            confidenceBadge.className = "px-2 py-0.5 bg-green-100 text-green-800 text-[10px] font-bold rounded";
        } else {
            confidenceBadge.className = "px-2 py-0.5 bg-yellow-100 text-yellow-800 text-[10px] font-bold rounded";
        }

        // Set DB results
        if (data.status === 'found') {
            dbStatusBadge.textContent = "VERIFIED MATCH";
            dbStatusBadge.className = "px-2 py-0.5 bg-green-100 text-green-800 text-[10px] font-bold rounded uppercase";
            dbOwner.textContent = data.data.owner_name;
            dbModel.textContent = data.data.vehicle_model;
            dbAlert.classList.add('hidden');
        } else {
            dbStatusBadge.textContent = "UNREGISTERED";
            dbStatusBadge.className = "px-2 py-0.5 bg-red-100 text-red-800 text-[10px] font-bold rounded uppercase";
            dbOwner.textContent = "UNKNOWN";
            dbModel.textContent = "UNKNOWN";
            dbAlertText.textContent = data.message || "Vehicle not found in registry.";
            dbAlert.classList.remove('hidden');
        }
    }
});
