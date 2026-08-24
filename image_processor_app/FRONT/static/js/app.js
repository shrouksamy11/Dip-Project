document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('fileInput');

    const originalPreview = document.getElementById('originalPreview');
    const processedPreview = document.getElementById('processedPreview');
    const restoredPreview = document.getElementById('restoredPreview');
    
    const origPlaceholder = document.getElementById('origPlaceholder');
    const procPlaceholder = document.getElementById('procPlaceholder');
    const restoredPlaceholder = document.getElementById('restoredPlaceholder');
    
    const processedBox = document.getElementById('processedBox');
    const restoredBox = document.getElementById('restoredBox');
    const displayGrid = document.getElementById('displayGrid');
    const processedTitle = document.getElementById('processedTitle');

    const loader = document.getElementById('loader');
    const applyBtn = document.getElementById('applyBtn');
    const downloadBtn = document.getElementById('downloadBtn');
    
    const normalOpButtons = document.querySelectorAll('.normal-op');
    let selectedOperation = null;

    const addNoiseBtn = document.getElementById('addNoiseBtn');
    const noiseTypeSelect = document.getElementById('noiseType');
    const restorationMethods = document.getElementById('restorationMethods');
    const restorationPlaceholder = document.getElementById('restorationPlaceholder');
    let noisyBlob = null; 
    let currentMode = 'normal';
    let currentDownloadSrc = null;

    let selectedFile = null;

    dropZone.addEventListener('click', () => fileInput.click());
    dropZone.addEventListener('dragover', (e) => { e.preventDefault(); dropZone.classList.add('dragover'); });
    dropZone.addEventListener('dragleave', () => { dropZone.classList.remove('dragover'); });
    dropZone.addEventListener('drop', (e) => { e.preventDefault(); dropZone.classList.remove('dragover'); handleFiles(e.dataTransfer.files); });
    fileInput.addEventListener('change', (e) => { handleFiles(e.target.files); });

    function handleFiles(files) {
        if (files.length > 0) {
            selectedFile = files[0];
            noisyBlob = null;
            const reader = new FileReader();
            reader.onload = (e) => {
                originalPreview.src = e.target.result;
                originalPreview.style.display = 'block';
                origPlaceholder.style.display = 'none';
                
                resetUI();
                
                if (selectedOperation) applyBtn.disabled = false;
                if (noiseTypeSelect.value) addNoiseBtn.disabled = false;
            };
            reader.readAsDataURL(selectedFile);
        }
    }

    function resetUI() {
        processedPreview.style.display = 'none';
        procPlaceholder.style.display = 'block';
        procPlaceholder.innerText = 'Waiting for operation...';
        processedTitle.innerHTML = 'Processed Image <i data-lucide="wand-2"></i>';
        
        restoredPreview.style.display = 'none';
        restoredPlaceholder.style.display = 'block';
        restoredPlaceholder.innerText = 'Waiting for restoration...';
        restoredBox.style.display = 'none';
        displayGrid.style.gridTemplateColumns = '1fr 1fr';
        
        restorationMethods.innerHTML = '';
        restorationMethods.style.display = 'none';
        restorationPlaceholder.style.display = 'block';
        
        downloadBtn.disabled = true;
        currentDownloadSrc = null;
    }

    function base64ToBlob(base64Data, contentType='image/png') {
        try {
            let base64 = base64Data;
            if (base64Data.includes(',')) {
                base64 = base64Data.split(',')[1];
            }
            const byteCharacters = atob(base64);
            const byteNumbers = new Array(byteCharacters.length);
            for (let i = 0; i < byteCharacters.length; i++) {
                byteNumbers[i] = byteCharacters.charCodeAt(i);
            }
            const byteArray = new Uint8Array(byteNumbers);
            return new Blob([byteArray], {type: contentType});
        } catch (e) {
            console.error('base64ToBlob error:', e);
            return null;
        }
    }

    normalOpButtons.forEach(btn => {
        btn.addEventListener('click', async () => {
            if (!selectedFile) { alert('Please upload an image first!'); return; }

            normalOpButtons.forEach(b => b.classList.remove('active'));
            restorationMethods.querySelectorAll('.op-btn').forEach(b => b.classList.remove('active'));
            
            btn.classList.add('active');
            selectedOperation = btn.dataset.op;
            currentMode = 'normal';
            
            resetUI();
            await processNormalImage();
        });
    });

    async function processNormalImage() {
        if (!selectedFile || !selectedOperation) return;

        const formData = new FormData();
        formData.append('image', selectedFile);
        formData.append('operation', selectedOperation);

        applyBtn.disabled = true;
        loader.style.display = 'inline-block';
        procPlaceholder.innerText = 'Processing...';

        try {
            const response = await fetch('/process', { method: 'POST', body: formData });
            const data = await response.json();

            if (data.processed_image) {
                processedPreview.src = `data:image/png;base64,${data.processed_image}`;
                processedPreview.style.display = 'block';
                procPlaceholder.style.display = 'none';
                currentDownloadSrc = processedPreview.src;
                downloadBtn.disabled = false;
            } else {
                alert('Error: ' + (data.error || 'Unknown error'));
            }
        } catch (err) {
            console.error(err);
            alert('Failed to connect to backend.');
        } finally {
            applyBtn.disabled = false;
            loader.style.display = 'none';
        }
    }

    applyBtn.addEventListener('click', () => {
        if (currentMode === 'normal') processNormalImage();
    });

    noiseTypeSelect.addEventListener('change', () => {
        if(selectedFile && noiseTypeSelect.value) addNoiseBtn.disabled = false;
    });

    addNoiseBtn.addEventListener('click', async () => {
        const type = noiseTypeSelect.value;
        if (!selectedFile || !type) return;

        currentMode = 'noise';
        normalOpButtons.forEach(b => b.classList.remove('active'));
        selectedOperation = null;

        const formData = new FormData();
        formData.append('image', selectedFile);
        formData.append('operation', type);

        addNoiseBtn.disabled = true;
        loader.style.display = 'inline-block';
        
        displayGrid.style.gridTemplateColumns = 'repeat(auto-fit, minmax(250px, 1fr))';
        restoredBox.style.display = 'flex';
        processedTitle.innerHTML = 'Noisy Image <i data-lucide="zap"></i>';
        
        procPlaceholder.style.display = 'block';
        procPlaceholder.innerText = 'Adding noise...';
        processedPreview.style.display = 'none';
        
        restoredPreview.style.display = 'none';
        restoredPlaceholder.style.display = 'block';
        restoredPlaceholder.innerText = 'Waiting for restoration...';

        try {
            const response = await fetch('/process', { method: 'POST', body: formData });
            const data = await response.json();

            if (data.processed_image) {
                const b64 = `data:image/png;base64,${data.processed_image}`;
                processedPreview.src = b64;
                processedPreview.style.display = 'block';
                procPlaceholder.style.display = 'none';
                
                noisyBlob = base64ToBlob(b64);
                if (!noisyBlob) {
                    throw new Error('Failed to create blob from processed image');
                }
                updateRestoration(type);
            } else {
                throw new Error(data.error || 'Unknown error from server');
            }
        } catch(e) {
            console.error('Add noise error:', e);
            alert('Error adding noise: ' + e.message);
            procPlaceholder.innerText = 'Error occurred.';
            restoredBox.style.display = 'none';
            displayGrid.style.gridTemplateColumns = '1fr 1fr';
        } finally {
            addNoiseBtn.disabled = false;
            loader.style.display = 'none';
        }
    });

    function updateRestoration(type) {
        restorationMethods.innerHTML = '';
        restorationMethods.style.display = 'flex';
        restorationPlaceholder.style.display = 'none';
        
        let html = '';
        if(type === 'salt_pepper_noise') {
            html += `<button class="btn-outline op-btn" data-op="restore_sp_average" style="width:100%;text-align:left;display:flex;align-items:center;gap:10px;padding:5px 10px;"><i data-lucide="layers"></i> Average Filter</button>`;
            html += `<button class="btn-outline op-btn" data-op="restore_sp_median" style="width:100%;text-align:left;display:flex;align-items:center;gap:10px;padding:5px 10px;"><i data-lucide="filter"></i> Median Filter</button>`;
            html += `<button class="btn-outline op-btn" data-op="restore_sp_outlier" style="width:100%;text-align:left;display:flex;align-items:center;gap:10px;padding:5px 10px;"><i data-lucide="scan"></i> Outlier Detection Method</button>`;
        } else if (type === 'gaussian_noise') {
            html += `<button class="btn-outline op-btn" data-op="restore_g_image_averaging" style="width:100%;text-align:left;display:flex;align-items:center;gap:10px;padding:5px 10px;"><i data-lucide="copy"></i> Image Averaging</button>`;
            html += `<button class="btn-outline op-btn" data-op="restore_g_average_filter" style="width:100%;text-align:left;display:flex;align-items:center;gap:10px;padding:5px 10px;"><i data-lucide="layers"></i> Average Filter</button>`;
        }
        restorationMethods.innerHTML = html;
        lucide.createIcons();

        restorationMethods.querySelectorAll('.op-btn').forEach(btn => {
            btn.addEventListener('click', async () => {
                restorationMethods.querySelectorAll('.op-btn').forEach(b => {
                    b.classList.remove('active');
                    b.style.background = 'transparent';
                    b.style.color = 'var(--text-primary)';
                });
                btn.classList.add('active');
                btn.style.background = 'var(--mauve-primary)';
                btn.style.color = 'white';

                await restoreImage(btn.dataset.op);
            });
        });
    }

    async function restoreImage(operation) {
        if (!noisyBlob) {
            alert('No noisy image available. Please add noise first.');
            return;
        }

        const formData = new FormData();
        formData.append('image', noisyBlob, 'noisy.png');
        formData.append('operation', operation);

        loader.style.display = 'inline-block';
        restoredPlaceholder.style.display = 'block';
        restoredPlaceholder.innerText = 'Restoring...';
        restoredPreview.style.display = 'none';

        try {
            const response = await fetch('/process', { method: 'POST', body: formData });
            const data = await response.json();

            if (data.processed_image) {
                restoredPreview.src = `data:image/png;base64,${data.processed_image}`;
                restoredPreview.style.display = 'block';
                restoredPlaceholder.style.display = 'none';
                
                currentDownloadSrc = restoredPreview.src;
                downloadBtn.disabled = false;
            } else {
                throw new Error(data.error || 'Unknown error from server');
            }
        } catch(e) {
            console.error('Restore error:', e);
            alert('Error restoring image: ' + e.message);
            restoredPlaceholder.innerText = 'Error occurred.';
        } finally {
            loader.style.display = 'none';
        }
    }

    downloadBtn.addEventListener('click', () => {
        if (!currentDownloadSrc) return;
        const link = document.createElement('a');
        link.download = `lumina_result.png`;
        link.href = currentDownloadSrc;
        link.click();
    });
});
