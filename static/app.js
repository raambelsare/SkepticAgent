document.addEventListener('DOMContentLoaded', () => {
    // API States
    let examplesData = {};
    const backendUrl = ''; // Relative to host since served together

    // DOM Elements - Settings Modal
    const settingsModal = document.getElementById('settings-modal');
    const openSettingsBtn = document.getElementById('open-settings-btn');
    const closeSettingsBtn = document.getElementById('close-settings-btn');
    const settingsForm = document.getElementById('settings-form');
    const geminiKeyInput = document.getElementById('gemini-key');
    const toggleKeyVisibility = document.getElementById('toggle-key-visibility');
    const clearKeyBtn = document.getElementById('clear-key-btn');

    // DOM Elements - Tabs
    const tabHeaders = document.querySelectorAll('.tab-header');
    const tabContents = document.querySelectorAll('.tab-content');
    const dashTabHeaders = document.querySelectorAll('.dash-tab-header');
    const dashTabContents = document.querySelectorAll('.dash-tab-content');

    // DOM Elements - Controls & Search
    const searchForm = document.getElementById('search-form');
    const searchInput = document.getElementById('search-input');
    const searchResults = document.getElementById('search-results');
    const manualForm = document.getElementById('manual-form');
    const examplesContainer = document.getElementById('examples-container');

    // DOM Elements - Dashboard sections
    const welcomeCard = document.getElementById('welcome-card');
    const dashboardResults = document.getElementById('dashboard-results');
    const loadingOverlay = document.getElementById('loading-overlay');

    // Dashboard values
    const dashCategory = document.getElementById('dash-category');
    const dashTitle = document.getElementById('dash-title');
    const dashAuthors = document.getElementById('dash-authors');
    const dashPublished = document.getElementById('dash-published');
    const dashSummary = document.getElementById('dash-summary');
    const dashScore = document.getElementById('dash-score');
    const dashStatus = document.getElementById('dash-status');
    const dashReplicationVal = document.getElementById('dash-replication-val');
    const dashReplicationBar = document.getElementById('dash-replication-bar');
    const dashReplicationRationale = document.getElementById('dash-replication-rationale');
    const dashPitfallsContainer = document.getElementById('dash-pitfalls-container');
    const dashClaimsContainer = document.getElementById('dash-claims-container');
    const dashActionsContainer = document.getElementById('dash-actions-container');
    const dashReadingsContainer = document.getElementById('dash-readings-container');

    // Load API Key from localStorage
    let geminiApiKey = localStorage.getItem('gemini_api_key') || '';
    if (geminiApiKey) {
        geminiKeyInput.value = geminiApiKey;
    }

    // Connect to server and check status
    checkBackendConnection();

    // Load Examples
    fetchExamples();

    // ----------------------------------------------------
    // EVENT LISTENERS
    // ----------------------------------------------------

    // Settings Modal
    openSettingsBtn.addEventListener('click', () => {
        settingsModal.style.display = 'flex';
    });

    closeSettingsBtn.addEventListener('click', () => {
        settingsModal.style.display = 'none';
    });

    settingsModal.addEventListener('click', (e) => {
        if (e.target === settingsModal) {
            settingsModal.style.display = 'none';
        }
    });

    toggleKeyVisibility.addEventListener('click', () => {
        const type = geminiKeyInput.getAttribute('type') === 'password' ? 'text' : 'password';
        geminiKeyInput.setAttribute('type', type);
        toggleKeyVisibility.querySelector('i').classList.toggle('fa-eye');
        toggleKeyVisibility.querySelector('i').classList.toggle('fa-eye-slash');
    });

    clearKeyBtn.addEventListener('click', () => {
        localStorage.removeItem('gemini_api_key');
        geminiApiKey = '';
        geminiKeyInput.value = '';
        alert('API Key cleared successfully.');
        settingsModal.style.display = 'none';
    });

    settingsForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const key = geminiKeyInput.value.strip ? geminiKeyInput.value.strip() : geminiKeyInput.value.trim();
        if (key) {
            localStorage.setItem('gemini_api_key', key);
            geminiApiKey = key;
            alert('Settings saved successfully.');
        } else {
            localStorage.removeItem('gemini_api_key');
            geminiApiKey = '';
        }
        settingsModal.style.display = 'none';
    });

    // Control Tab Switcher
    tabHeaders.forEach(header => {
        header.addEventListener('click', () => {
            tabHeaders.forEach(h => h.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));

            header.classList.add('active');
            const tabId = header.getAttribute('data-tab');
            document.getElementById(tabId).classList.add('active');
        });
    });

    // Dashboard Tab Switcher
    dashTabHeaders.forEach(header => {
        header.addEventListener('click', () => {
            dashTabHeaders.forEach(h => h.classList.remove('active'));
            dashTabContents.forEach(c => c.classList.remove('active'));

            header.classList.add('active');
            const tabId = header.getAttribute('data-dash-tab');
            document.getElementById(tabId).classList.add('active');
        });
    });

    // arXiv Search submission
    searchForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const query = searchInput.value.trim();
        if (!query) return;

        searchResults.innerHTML = '<div class="empty-state"><i class="fa-solid fa-circle-notch fa-spin"></i><p>Searching arXiv...</p></div>';

        fetch(`${backendUrl}/api/search?q=${encodeURIComponent(query)}`)
            .then(res => {
                if (!res.ok) throw new Error('Search failed');
                return res.json();
            })
            .then(data => {
                renderSearchResults(data);
            })
            .catch(err => {
                console.error(err);
                searchResults.innerHTML = `
                    <div class="empty-state">
                        <i class="fa-solid fa-circle-exclamation text-danger"></i>
                        <p>Search failed. Please check backend connection.</p>
                    </div>
                `;
            });
    });

    // Manual Form Submission
    manualForm.addEventListener('submit', (e) => {
        e.preventDefault();
        
        if (!checkKeyConfigured()) return;

        const payload = {
            title: document.getElementById('manual-title').value.trim(),
            authors: document.getElementById('manual-authors').value.split(',').map(a => a.trim()).filter(a => a),
            abstract: document.getElementById('manual-abstract').value.trim(),
            custom_text: document.getElementById('manual-abstract').value.trim(),
            published: new Date().toISOString().split('T')[0],
            primary_category: 'Manual Input',
            api_key: geminiApiKey
        };

        runSkepticAudit(payload);
    });

    // ----------------------------------------------------
    // CORE FUNCTIONS
    // ----------------------------------------------------

    function checkBackendConnection() {
        const statusDot = document.getElementById('backend-status');
        fetch(`${backendUrl}/api/examples`)
            .then(res => {
                if (res.ok) {
                    statusDot.style.backgroundColor = 'var(--success)';
                    statusDot.style.boxShadow = '0 0 10px var(--success)';
                    statusDot.title = 'Backend connected';
                }
            })
            .catch(err => {
                statusDot.style.backgroundColor = 'var(--danger)';
                statusDot.style.boxShadow = '0 0 10px var(--danger)';
                statusDot.title = 'Backend disconnected. Start app.py server!';
            });
    }

    function checkKeyConfigured() {
        if (!geminiApiKey) {
            alert('A Gemini API Key is required to analyze new papers. Please configure it in the Settings modal (top-right gear icon).');
            settingsModal.style.display = 'flex';
            return false;
        }
        return true;
    }

    function fetchExamples() {
        fetch(`${backendUrl}/api/examples`)
            .then(res => res.json())
            .then(data => {
                examplesData = data;
                renderExamples(data);
            })
            .catch(err => {
                console.error('Error fetching examples:', err);
                examplesContainer.innerHTML = `
                    <div class="empty-state">
                        <i class="fa-solid fa-circle-exclamation"></i>
                        <p>Could not load examples. Check backend connection.</p>
                    </div>
                `;
            });
    }

    function renderExamples(examples) {
        examplesContainer.innerHTML = '';
        
        Object.entries(examples).forEach(([key, value]) => {
            const card = document.createElement('div');
            card.className = 'example-card';
            card.setAttribute('data-id', key);
            
            let statusClass = 'status-warning';
            if (value.skepticism_score < 30) statusClass = 'status-solid';
            else if (value.skepticism_score > 70) statusClass = 'status-skeptic';

            card.innerHTML = `
                <div class="example-info">
                    <h4>${value.title}</h4>
                    <p>${value.authors[0]} et al. (${value.published.split('-')[0]})</p>
                </div>
                <div class="example-status ${statusClass}">
                    Score: ${value.skepticism_score}
                </div>
            `;
            
            card.addEventListener('click', () => {
                loadPrecomputedExample(key);
            });
            
            examplesContainer.appendChild(card);
        });
    }

    function renderSearchResults(papers) {
        searchResults.innerHTML = '';
        if (papers.length === 0) {
            searchResults.innerHTML = `
                <div class="empty-state">
                    <i class="fa-solid fa-magnifying-glass-minus"></i>
                    <p>No papers found. Try adjusting keywords.</p>
                </div>
            `;
            return;
        }

        papers.forEach(paper => {
            const div = document.createElement('div');
            div.className = 'search-result-item';
            div.innerHTML = `
                <h4>${paper.title}</h4>
                <div class="result-authors">${paper.authors.slice(0, 3).join(', ')}${paper.authors.length > 3 ? ' et al.' : ''}</div>
                <div class="result-meta">
                    <span class="result-date">${paper.published}</span>
                    <span class="result-badge">${paper.primary_category}</span>
                </div>
            `;
            
            div.addEventListener('click', () => {
                if (checkKeyConfigured()) {
                    if (confirm(`Start skepticism audit of "${paper.title}"?\n\nThis will download text segments and call Gemini API.`)) {
                        const payload = {
                            arxiv_id: paper.id,
                            title: paper.title,
                            authors: paper.authors,
                            abstract: paper.summary,
                            pdf_url: paper.pdf_url,
                            published: paper.published,
                            primary_category: paper.primary_category,
                            api_key: geminiApiKey
                        };
                        runSkepticAudit(payload);
                    }
                }
            });
            searchResults.appendChild(div);
        });
    }

    function runSkepticAudit(payload) {
        // Show loading screen and reset steps
        loadingOverlay.style.display = 'flex';
        resetLoaderSteps();
        
        // Start simulated loader messages
        const stepIntervals = animateLoaderSteps();

        fetch(`${backendUrl}/api/analyze`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(payload)
        })
        .then(async res => {
            // Stop loader intervals
            stepIntervals.forEach(interval => clearInterval(interval));
            
            if (!res.ok) {
                const errorData = await res.json().catch(() => ({}));
                throw new Error(errorData.detail || 'Audit analysis failed');
            }
            return res.json();
        })
        .then(data => {
            loadingOverlay.style.display = 'none';
            displayDashboard(data);
        })
        .catch(err => {
            stepIntervals.forEach(interval => clearInterval(interval));
            loadingOverlay.style.display = 'none';
            alert(`Analysis Error: ${err.message}`);
        });
    }

    // Simulated Loader Animations
    function resetLoaderSteps() {
        const steps = document.querySelectorAll('.loader-steps .step-item');
        steps.forEach((step, idx) => {
            if (idx === 0) {
                step.className = 'step-item active';
                step.innerHTML = '<i class="fa-solid fa-circle-notch fa-spin"></i> Fetching research material...';
            } else {
                step.className = 'step-item';
                const text = getStepOriginalText(idx);
                step.innerHTML = `<i class="fa-regular fa-circle"></i> ${text}`;
            }
        });
    }

    function getStepOriginalText(index) {
        const texts = [
            'Fetching research material...',
            'Extracting methodology & text segments...',
            'Analyzing statistical power & controls...',
            'Evaluation of claiming strength...',
            'Formatting skeptic audit matrix...'
        ];
        return texts[index];
    }

    function animateLoaderSteps() {
        const steps = document.querySelectorAll('.loader-steps .step-item');
        const intervals = [];
        
        // Progressively mark steps as active/done
        const timings = [0, 4000, 9000, 15000, 22000];
        
        timings.forEach((delay, idx) => {
            const timer = setTimeout(() => {
                if (idx > 0) {
                    // Mark previous step as done
                    const prevStep = steps[idx - 1];
                    prevStep.className = 'step-item done';
                    prevStep.innerHTML = `<i class="fa-solid fa-circle-check"></i> ${getStepOriginalText(idx - 1)}`;
                    
                    // Mark current step as active
                    const currentStep = steps[idx];
                    currentStep.className = 'step-item active';
                    currentStep.innerHTML = `<i class="fa-solid fa-circle-notch fa-spin"></i> ${getStepOriginalText(idx)}`;
                }
            }, delay);
            intervals.push(timer);
        });

        return intervals;
    }

    function loadPrecomputedExample(key) {
        const data = examplesData[key];
        if (data) {
            displayDashboard(data);
            // Switch tabs if in manual/search view, just to show details clearly
            welcomeCard.style.display = 'none';
            dashboardResults.style.display = 'block';
        }
    }

    function displayDashboard(data) {
        welcomeCard.style.display = 'none';
        dashboardResults.style.display = 'block';

        // Render header details
        dashCategory.textContent = data.primary_category || 'N/A';
        dashTitle.textContent = data.title || 'Untitled';
        dashAuthors.textContent = Array.isArray(data.authors) ? data.authors.join(', ') : (data.authors || 'Unknown');
        dashPublished.textContent = data.published || 'N/A';
        dashSummary.textContent = data.summary || 'No summary audit compiled.';

        // Render Score Indicator & Status badge
        animateGauge(data.skepticism_score);
        
        // Status Badge styling
        dashStatus.textContent = data.status || 'Unknown';
        dashStatus.className = 'status-badge';
        const score = data.skepticism_score;
        if (score < 25) {
            dashStatus.classList.add('status-solid');
        } else if (score < 60) {
            dashStatus.classList.add('status-warning');
        } else {
            dashStatus.classList.add('status-skeptic');
        }

        // Replication Likelihood
        dashReplicationVal.textContent = data.replication_likelihood || 'N/A';
        dashReplicationRationale.textContent = data.replication_rationale || '';
        
        // Set replication percentage bar
        let repPct = 50;
        if (data.replication_likelihood.toLowerCase().includes('low') || data.replication_likelihood.includes('<')) {
            repPct = 10;
        } else if (data.replication_likelihood.toLowerCase().includes('high') || data.replication_likelihood.includes('>')) {
            repPct = 90;
        }
        dashReplicationBar.style.width = `${repPct}%`;
        
        // Dynamic color for replication bar
        if (repPct < 30) {
            dashReplicationBar.style.backgroundColor = 'var(--danger)';
        } else if (repPct > 70) {
            dashReplicationBar.style.backgroundColor = 'var(--success)';
        } else {
            dashReplicationBar.style.backgroundColor = 'var(--warning)';
        }

        // Render Pitfalls
        renderPitfallsList(data.pitfalls_detected || []);

        // Render Claims vs Critique Table
        renderClaimsTable(data.claims_evaluation || []);

        // Render Action Plan Checklist
        renderActionsList(data.actionable_next_steps || []);

        // Render Suggested Readings
        renderReadingsList(data.suggested_reading || []);

        // Reset subtab to first
        dashTabHeaders[0].click();

        // Scroll to dashboard top
        dashboardResults.scrollIntoView({ behavior: 'smooth' });
    }

    function renderPitfallsList(pitfalls) {
        dashPitfallsContainer.innerHTML = '';
        if (pitfalls.length === 0) {
            dashPitfallsContainer.innerHTML = '<div class="empty-state"><p>No specific methodological pitfalls detected.</p></div>';
            return;
        }

        pitfalls.forEach(item => {
            let badgeClass = 'status-solid';
            if (item.status === 'WARNING' || item.severity === 'MEDIUM') badgeClass = 'status-warning';
            if (item.status === 'FAIL' || item.severity === 'HIGH') badgeClass = 'status-skeptic';

            const div = document.createElement('div');
            div.className = 'pitfall-item';
            div.innerHTML = `
                <div class="pitfall-badge-wrapper">
                    <span class="pitfall-badge ${badgeClass}">${item.status || item.severity}</span>
                </div>
                <div class="pitfall-content">
                    <h4>${item.category}</h4>
                    <p>${item.description}</p>
                </div>
            `;
            dashPitfallsContainer.appendChild(div);
        });
    }

    function renderClaimsTable(claims) {
        dashClaimsContainer.innerHTML = '';
        if (claims.length === 0) {
            dashClaimsContainer.innerHTML = '<tr><td colspan="3" class="text-center">No claim comparisons analyzed.</td></tr>';
            return;
        }

        claims.forEach(item => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td class="claim-col">${item.claim}</td>
                <td>${item.evidence}</td>
                <td class="critique-col">${item.critique}</td>
            `;
            dashClaimsContainer.appendChild(tr);
        });
    }

    function renderActionsList(actions) {
        dashActionsContainer.innerHTML = '';
        if (actions.length === 0) {
            dashActionsContainer.innerHTML = '<p>No specific actionable recommendations.</p>';
            return;
        }

        actions.forEach((action, idx) => {
            const div = document.createElement('div');
            div.className = 'action-item';
            div.innerHTML = `
                <div class="action-checkbox" id="action-cb-${idx}">
                    <i class="fa-solid fa-check"></i>
                </div>
                <div class="action-text">${action}</div>
            `;
            
            div.addEventListener('click', () => {
                div.classList.toggle('checked');
            });
            dashActionsContainer.appendChild(div);
        });
    }

    function renderReadingsList(readings) {
        dashReadingsContainer.innerHTML = '';
        if (readings.length === 0) {
            dashReadingsContainer.innerHTML = '<p class="subtext">No additional readings loaded.</p>';
            return;
        }

        readings.forEach(title => {
            const li = document.createElement('li');
            li.className = 'reading-item';
            li.innerHTML = `
                <i class="fa-solid fa-circle-arrow-right"></i>
                <div class="reading-title">${title}</div>
            `;
            
            // Search Google Scholar on click
            li.addEventListener('click', () => {
                window.open(`https://scholar.google.com/scholar?q=${encodeURIComponent(title)}`, '_blank');
            });
            dashReadingsContainer.appendChild(li);
        });
    }

    // ----------------------------------------------------
    // CANVAS GAUGE ANIMATION
    // ----------------------------------------------------

    let gaugeAnimationId = null;

    function animateGauge(targetScore) {
        const canvas = document.getElementById('scoreGauge');
        const ctx = canvas.getContext('2d');
        const dScore = document.getElementById('dash-score');
        
        let currentVal = 0;
        
        if (gaugeAnimationId) {
            cancelAnimationFrame(gaugeAnimationId);
        }

        const size = canvas.width;
        const center = size / 2;
        const radius = center - 12; // margin

        function drawFrame() {
            ctx.clearRect(0, 0, size, size);
            
            // Draw background track ring
            ctx.beginPath();
            ctx.arc(center, center, radius, 0, 2 * Math.PI);
            ctx.strokeStyle = 'rgba(255, 255, 255, 0.05)';
            ctx.lineWidth = 14;
            ctx.stroke();

            // Set color based on current value
            let strokeColor = 'var(--success)';
            let glowColor = 'rgba(16, 185, 129, 0.4)';
            if (currentVal >= 25 && currentVal < 60) {
                strokeColor = 'var(--warning)';
                glowColor = 'rgba(245, 158, 11, 0.4)';
            } else if (currentVal >= 60) {
                strokeColor = 'var(--danger)';
                glowColor = 'rgba(244, 63, 94, 0.4)';
            }

            // Draw progress arc
            const startAngle = -0.5 * Math.PI; // Top center
            const endAngle = startAngle + (currentVal / 100) * 2 * Math.PI;
            
            // Apply glow
            ctx.shadowBlur = 15;
            ctx.shadowColor = strokeColor === 'var(--success)' ? '#10b981' : (strokeColor === 'var(--warning)' ? '#f59e0b' : '#f43f5e');

            ctx.beginPath();
            ctx.arc(center, center, radius, startAngle, endAngle);
            ctx.strokeStyle = strokeColor === 'var(--success)' ? '#10b981' : (strokeColor === 'var(--warning)' ? '#f59e0b' : '#f43f5e');
            ctx.lineWidth = 14;
            ctx.lineCap = 'round';
            ctx.stroke();
            
            // Reset shadows
            ctx.shadowBlur = 0;

            dScore.textContent = Math.round(currentVal);

            if (currentVal < targetScore) {
                currentVal += Math.max((targetScore - currentVal) / 10, 0.5);
                if (currentVal > targetScore) currentVal = targetScore;
                gaugeAnimationId = requestAnimationFrame(drawFrame);
            }
        }

        drawFrame();
    }
});
