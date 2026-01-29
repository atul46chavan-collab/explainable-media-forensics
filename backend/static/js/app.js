document.addEventListener('DOMContentLoaded', () => {
    // Elements - Navigation
    const navLinks = document.querySelectorAll('#mainNav a');
    const sections = {
        dashboard: document.getElementById('dashboardSection'),
        history: document.getElementById('historySection'),
        modelInfo: document.getElementById('modelInfoSection')
    };

    // Elements - Dashboard
    const dropZone = document.getElementById('drop-zone');
    const selectFileBtn = document.getElementById('selectFileBtn');
    const imageInput = document.getElementById('imageInput');
    const loadingOverlay = document.getElementById('loadingOverlay');
    const resultsSection = document.getElementById('resultsSection');
    const viewDetailedReportBtn = document.getElementById('viewDetailedReportBtn');

    // Elements - History
    const historyTableBody = document.getElementById('historyTableBody');

    // Elements - Model Info
    const modelAlgorithm = document.getElementById('modelAlgorithm');
    const modelType = document.getElementById('modelType');
    const modelAccuracy = document.getElementById('modelAccuracy');
    const modelLastTrained = document.getElementById('modelLastTrained');
    const modelTotalFeatures = document.getElementById('modelTotalFeatures');
    const modelFeatureGroups = document.getElementById('modelFeatureGroups');
    const modelDatasetDescription = document.getElementById('modelDatasetDescription');

    // Elements - Modal
    const reportModal = document.getElementById('reportModal');
    const reportHtmlContainer = document.getElementById('reportHtmlContainer');
    const downloadReportBtn = document.getElementById('downloadReportBtn');
    const closeModalElements = document.querySelectorAll('.close-modal, .close-modal-btn');

    let featuresChart = null;
    let currentHtmlReport = "";

    // --- Navigation Logic ---
    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const sectionId = link.getAttribute('data-section');
            switchSection(sectionId);
        });
    });

    function switchSection(id) {
        // Update Nav
        navLinks.forEach(link => {
            if (link.getAttribute('data-section') === id) {
                link.classList.add('active');
            } else {
                link.classList.remove('active');
            }
        });

        // Update Sections
        Object.keys(sections).forEach(key => {
            if (key === id) {
                sections[key].classList.remove('hidden-section');
                sections[key].classList.add('active-section');
            } else {
                sections[key].classList.add('hidden-section');
                sections[key].classList.remove('active-section');
            }
        });

        // Trigger Data Fetch
        if (id === 'history') fetchHistory();
        if (id === 'modelInfo') fetchModelInfo();
    }

    // --- Dashboard Logic ---

    // Handle button click for file selection
    selectFileBtn.addEventListener('click', () => imageInput.click());

    // Handle file input change
    imageInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            analyzeImage(e.target.files[0]);
        }
    });

    // Handle Drag & Drop
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('glassmorphism-hover'); // Simple visual cue
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        if (e.dataTransfer.files.length > 0) {
            analyzeImage(e.dataTransfer.files[0]);
        }
    });

    async function analyzeImage(file) {
        const formData = new FormData();
        formData.append('image', file);

        loadingOverlay.classList.remove('hidden');
        resultsSection.classList.add('hidden');

        try {
            const response = await fetch('/api/analyze/image', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (data.success !== false) {
                updateDashboardUI(data);
                switchSection('dashboard');
            } else {
                alert('Analysis Error: ' + (data.error || 'Unknown error'));
            }
        } catch (error) {
            console.error('Error:', error);
            alert('An error occurred during analysis.');
        } finally {
            loadingOverlay.classList.add('hidden');
        }
    }

    function updateDashboardUI(data) {
        resultsSection.classList.remove('hidden');
        resultsSection.scrollIntoView({ behavior: 'smooth' });

        // Update Prediction Badge
        const badge = document.getElementById('predictionBadge');
        badge.textContent = data.prediction;
        badge.className = 'badge ' + (data.prediction === 'REAL' ? 'badge-real' : 'badge-fake');

        // Update Progress Circle
        const confidence = data.confidence * 100;
        const circle = document.getElementById('confidenceCircle');
        const valueText = document.getElementById('confidenceValue');

        // Progress ring logic (circumference 283)
        const offset = 283 - (283 * confidence / 100);
        circle.style.strokeDashoffset = offset;
        circle.style.stroke = data.prediction === 'REAL' ? '#00e676' : '#ff5252';

        // Animate number
        animateValue(valueText, 0, Math.round(confidence), 1000);

        // Update Bars
        const scores = {
            real: data.prediction === 'REAL' ? confidence : (100 - confidence),
            fake: data.prediction === 'FAKE' ? confidence : (100 - confidence)
        };
        document.getElementById('realProgressBar').style.width = scores.real + '%';
        document.getElementById('fakeProgressBar').style.width = scores.fake + '%';
        document.getElementById('realScoreText').textContent = Math.round(scores.real) + '%';
        document.getElementById('fakeScoreText').textContent = Math.round(scores.fake) + '%';

        // Update Reasoning
        document.getElementById('reasoningLevel').textContent = data.confidence_level.toUpperCase() + ' CONFIDENCE';
        document.getElementById('conclusionParagraph').textContent = data.report_text.split('\n\nFORENSIC CONCLUSIONS:\n')[1]?.split('\n\nKEY FORENSIC FINDINGS:')[0] || "Analysis identifies architectural fingerprints in the digital medium.";

        const factorsList = document.getElementById('factorsList');
        factorsList.innerHTML = '';
        data.forensic_reasoning.contributing_factors.forEach(factor => {
            const li = document.createElement('li');
            li.textContent = factor;
            factorsList.appendChild(li);
        });

        // Render Features Chart
        const chartData = Object.entries(data.forensic_reasoning.forensic_analysis).map(([name, importanceStr]) => ({
            name: name,
            importance: parseFloat(importanceStr.split(': ')[1])
        })).sort((a, b) => b.importance - a.importance).slice(0, 5);

        renderChart(chartData);

        // Store HTML Report
        currentHtmlReport = data.html_report;
    }

    // --- History Logic ---

    async function fetchHistory() {
        try {
            const response = await fetch('/api/history');
            const history = await response.json();
            renderHistory(history);
        } catch (e) { console.error('History fetch failed', e); }
    }

    function renderHistory(history) {
        historyTableBody.innerHTML = '';
        if (history.length === 0) {
            historyTableBody.innerHTML = '<tr><td colspan="5" style="text-align:center">No analysis history yet.</td></tr>';
            return;
        }

        history.forEach(item => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${item.filename}</td>
                <td><span class="badge ${item.prediction === 'REAL' ? 'badge-real' : 'badge-fake'}">${item.prediction}</span></td>
                <td>${Math.round(item.confidence * 100)}%</td>
                <td>${new Date(item.timestamp).toLocaleString()}</td>
                <td><button class="btn btn-primary btn-sm view-history-report" data-id="${item.id}">View Report</button></td>
            `;

            row.querySelector('.view-history-report').addEventListener('click', () => {
                showReportModal(item.html_report);
            });

            historyTableBody.appendChild(row);
        });
    }

    // --- Model Info Logic ---

    async function fetchModelInfo() {
        try {
            const response = await fetch('/api/model-info');
            const info = await response.json();

            modelAlgorithm.textContent = info.algorithm;
            modelType.textContent = info.model_type;
            modelAccuracy.textContent = info.accuracy;
            modelLastTrained.textContent = new Date(info.last_trained).toLocaleString();
            modelTotalFeatures.textContent = info.total_features;
            modelDatasetDescription.textContent = info.dataset_description;

            modelFeatureGroups.innerHTML = '';
            info.feature_groups.forEach(group => {
                const li = document.createElement('li');
                li.textContent = group;
                modelFeatureGroups.appendChild(li);
            });
        } catch (e) { console.error('Model info fetch failed', e); }
    }

    // --- Modal Logic ---

    viewDetailedReportBtn.addEventListener('click', () => {
        showReportModal(currentHtmlReport);
    });

    function showReportModal(html) {
        if (!html) return;
        reportHtmlContainer.innerHTML = html;
        reportModal.classList.remove('hidden');
    }

    closeModalElements.forEach(el => {
        el.addEventListener('click', () => {
            reportModal.classList.add('hidden');
        });
    });

    downloadReportBtn.addEventListener('click', () => {
        const blob = new Blob([reportHtmlContainer.innerText], { type: 'text/plain' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `Forensic_Report.txt`;
        a.click();
    });

    // --- Utilities ---

    function animateValue(obj, start, end, duration) {
        let startTimestamp = null;
        const step = (timestamp) => {
            if (!startTimestamp) startTimestamp = timestamp;
            const progress = Math.min((timestamp - startTimestamp) / duration, 1);
            obj.innerHTML = Math.floor(progress * (end - start) + start);
            if (progress < 1) {
                window.requestAnimationFrame(step);
            }
        };
        window.requestAnimationFrame(step);
    }

    function renderChart(features) {
        const ctx = document.getElementById('featuresChart').getContext('2d');
        if (featuresChart) featuresChart.destroy();

        const labels = features.map(f => f.name.replace(/_/g, ' '));
        const values = features.map(f => f.importance);

        featuresChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Impact Score',
                    data: values,
                    backgroundColor: 'rgba(0, 242, 254, 0.5)',
                    borderColor: 'rgba(0, 242, 254, 1)',
                    borderWidth: 1
                }]
            },
            options: {
                indexAxis: 'y',
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    x: { beginAtZero: true, grid: { color: 'rgba(255, 255, 255, 0.1)' }, ticks: { color: '#a0a0a0' } },
                    y: { grid: { display: false }, ticks: { color: '#e0e0e0', font: { size: 10 } } }
                },
                plugins: { legend: { display: false } }
            }
        });
    }
});
