document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const uploadSection = document.getElementById('upload-section');
    const processingState = document.getElementById('processing-state');
    const dropZoneContent = document.querySelector('.drop-zone-content');
    const resultSection = document.getElementById('result-section');
    const newUploadBtn = document.getElementById('new-upload-btn');
    const copyJsonBtn = document.getElementById('copy-json-btn');

    let currentReport = null;

    // Handle File Selection
    dropZone.addEventListener('click', () => fileInput.click());

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleUpload(e.target.files[0]);
        }
    });

    // Drag and Drop
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('drag-over');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('drag-over');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('drag-over');
        if (e.dataTransfer.files.length > 0) {
            handleUpload(e.dataTransfer.files[0]);
        }
    });

    // Main Upload Handler
    async function handleUpload(file) {
        if (!file.name.match(/\.(xlsx|xls)$/i)) {
            alert('Please upload an Excel file (.xlsx or .xls)');
            return;
        }

        // Switch to processing state
        dropZoneContent.classList.add('hidden');
        processingState.classList.remove('hidden');
        
        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await fetch('/upload', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.detail || 'Failed to process file');
            }

            const data = await response.json();
            currentReport = data;
            renderReport(data, file.name);
            
            // Switch to result state
            uploadSection.classList.add('hidden');
            resultSection.classList.remove('hidden');
        } catch (error) {
            console.error(error);
            alert('Error: ' + error.message);
            // Reset state
            processingState.classList.add('hidden');
            dropZoneContent.classList.remove('hidden');
        }
    }

    function renderReport(data, filename) {
        document.getElementById('report-filename').textContent = filename;
        document.getElementById('stat-rows').textContent = data.total_rows.toLocaleString();
        document.getElementById('stat-cols').textContent = data.total_columns;
        document.getElementById('stat-domain').textContent = data.data_explanation.domain;
        document.getElementById('data-overview').textContent = data.data_explanation.overview;

        // Observations
        const observationList = document.getElementById('key-observations');
        observationList.innerHTML = '';
        data.data_explanation.key_observations.forEach(obs => {
            const tag = document.createElement('span');
            tag.className = 'tag';
            tag.textContent = obs;
            observationList.appendChild(tag);
        });

        // Columns Table
        const tbody = document.querySelector('#columns-table tbody');
        tbody.innerHTML = '';
        data.column_features.forEach(col => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td><strong>${col.name}</strong></td>
                <td><code>${col.dtype}</code></td>
                <td>${col.description}</td>
                <td>${col.null_count !== null ? col.null_count : 'N/A'}</td>
                <td>${col.unique_count !== null ? col.unique_count : 'N/A'}</td>
                <td>${(col.sample_values || []).slice(0, 3).join(', ')}...</td>
            `;
            tbody.appendChild(tr);
        });

        // Business Insights
        const insightsList = document.getElementById('business-insights');
        insightsList.innerHTML = '';
        data.recommendations.business_insights.forEach(insight => {
            const li = document.createElement('li');
            li.textContent = insight;
            insightsList.appendChild(li);
        });

        // Report Suggestions
        const reportContainer = document.getElementById('report-suggestions');
        reportContainer.innerHTML = '';
        data.recommendations.report_suggestions.forEach(sug => {
            const div = document.createElement('div');
            div.className = 'viz-item';
            div.style.marginBottom = '1rem';
            div.innerHTML = `
                <h4>${sug.report_name}</h4>
                <p style="font-size: 0.85rem; color: var(--text-dim)">${sug.description}</p>
                <p style="font-size: 0.8rem; margin-top: 0.5rem"><strong>Metrics:</strong> ${sug.key_metrics.join(', ')}</p>
            `;
            reportContainer.appendChild(div);
        });

        // Stats & Anomalies
        fillList('statistical-tests', data.recommendations.statistical_analysis.recommended_tests);
        fillList('anomalies', data.recommendations.anomaly_detection.detected_anomalies);
        fillList('data-handling', data.recommendations.data_handling.cleaning_steps);
        fillList('nl-questions', data.recommendations.natural_language_questions);

        // Visualizations
        const vizContainer = document.getElementById('viz-container');
        vizContainer.innerHTML = '';
        data.recommendations.visualization.forEach(viz => {
            const div = document.createElement('div');
            div.className = 'viz-item';
            div.innerHTML = `
                <h4>${viz.chart_type}</h4>
                <p style="font-size: 0.85rem"><strong>Columns:</strong> ${viz.columns.join(', ')}</p>
                <p style="font-size: 0.85rem; color: var(--text-dim); margin-top: 0.3rem">${viz.purpose}</p>
            `;
            vizContainer.appendChild(div);
        });
    }

    function fillList(id, items) {
        const el = document.getElementById(id);
        el.innerHTML = '';
        (items || []).forEach(item => {
            const li = document.createElement('li');
            li.textContent = item;
            el.appendChild(li);
        });
    }

    newUploadBtn.addEventListener('click', () => {
        resultSection.classList.add('hidden');
        uploadSection.classList.remove('hidden');
        processingState.classList.add('hidden');
        dropZoneContent.classList.remove('hidden');
        fileInput.value = '';
    });

    copyJsonBtn.addEventListener('click', () => {
        if (currentReport) {
            navigator.clipboard.writeText(JSON.stringify(currentReport, null, 2));
            alert('JSON copied to clipboard!');
        }
    });
});
