/**
 * Market Search Agents - Frontend Application
 * Handles UI interactions and API communication
 */

// ============================================
// State Management
// ============================================

const state = {
    currentAnalysisId: null,
    currentResults: null,
    pollingInterval: null,
    isPolling: false
};

// ============================================
// DOM Elements
// ============================================

const analysisForm = document.getElementById('analysisForm');
const topicInput = document.getElementById('topic');
const formStatus = document.getElementById('formStatus');
const statusPanel = document.getElementById('statusPanel');
const resultsContainer = document.getElementById('resultsContainer');
const technicalResults = document.getElementById('technicalResults');
const uiResults = document.getElementById('uiResults');
const historyContainer = document.getElementById('historyContainer');
const toast = document.getElementById('toast');

// ============================================
// Event Listeners
// ============================================

analysisForm.addEventListener('submit', handleAnalysisSubmit);
window.addEventListener('load', initializePage);

// ============================================
// Core Functions
// ============================================

async function handleAnalysisSubmit(e) {
    e.preventDefault();
    
    const topic = topicInput.value.trim();
    
    if (!topic) {
        showToast('Please enter a topic', 'error');
        return;
    }
    
    try {
        analysisForm.querySelector('button').disabled = true;
        showStatus('info', '📤 Submitting analysis request...');
        
        const response = await fetch('/api/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ topic })
        });
        
        if (!response.ok) {
            throw new Error(`API error: ${response.status}`);
        }
        
        const result = await response.json();
        state.currentAnalysisId = result.analysis_id;
        state.currentResults = result;
        
        showStatus('info', `✅ Analysis queued: ${result.analysis_id}`);
        showToast('Analysis submitted! Monitoring progress...', 'success');
        
        // Start polling for results
        startPolling();
        
        // Clear input
        topicInput.value = '';
        
    } catch (error) {
        console.error('Error:', error);
        showStatus('error', `❌ Error: ${error.message}`);
        showToast('Failed to submit analysis', 'error');
    } finally {
        analysisForm.querySelector('button').disabled = false;
    }
}

function startPolling() {
    if (state.isPolling) return;
    
    state.isPolling = true;
    
    // Poll immediately, then every 2 seconds
    checkAnalysisStatus();
    state.pollingInterval = setInterval(checkAnalysisStatus, 2000);
}

function stopPolling() {
    if (state.pollingInterval) {
        clearInterval(state.pollingInterval);
        state.pollingInterval = null;
    }
    state.isPolling = false;
}

async function checkAnalysisStatus() {
    if (!state.currentAnalysisId) return;
    
    try {
        const response = await fetch(`/api/results/${state.currentAnalysisId}`);
        
        if (!response.ok) {
            if (response.status === 404) {
                // Still processing
                updateStatusPanel('running', state.currentAnalysisId);
                return;
            }
            throw new Error(`API error: ${response.status}`);
        }
        
        const result = await response.json();
        state.currentResults = result;
        
        if (result.status === 'completed') {
            stopPolling();
            updateStatusPanel('completed', state.currentAnalysisId);
            displayResults(result);
            showToast('Analysis completed!', 'success');
            loadHistory();
        } else if (result.status === 'failed') {
            stopPolling();
            updateStatusPanel('failed', state.currentAnalysisId);
            showStatus('error', `❌ Analysis failed: ${result.errors?.join(', ') || 'Unknown error'}`);
            showToast('Analysis failed', 'error');
        } else if (result.status === 'running') {
            updateStatusPanel('running', state.currentAnalysisId);
        }
        
    } catch (error) {
        console.error('Polling error:', error);
        // Continue polling
    }
}

function updateStatusPanel(status, analysisId) {
    const statusBadges = {
        'running': { icon: '⏳', text: 'Running', class: 'running' },
        'queued': { icon: '📋', text: 'Queued', class: 'queued' },
        'completed': { icon: '✅', text: 'Completed', class: 'completed' },
        'failed': { icon: '❌', text: 'Failed', class: 'failed' }
    };
    
    const badge = statusBadges[status];
    const content = `
        <div class="status-item">
            ${status === 'running' ? '<div class="spinner"></div>' : badge.icon}
            <div>
                <div><strong>${analysisId}</strong></div>
                <span class="status-badge ${badge.class}">${badge.text}</span>
            </div>
        </div>
    `;
    
    statusPanel.innerHTML = content;
}

function displayResults(result) {
    resultsContainer.style.display = 'block';
    
    if (result.technical_insights) {
        technicalResults.innerHTML = formatMarkdown(result.technical_insights);
    } else {
        technicalResults.innerHTML = '<p>No technical insights available</p>';
    }
    
    if (result.ui_recommendations) {
        uiResults.innerHTML = formatMarkdown(result.ui_recommendations);
    } else {
        uiResults.innerHTML = '<p>No UI recommendations available</p>';
    }
    
    // Scroll to results
    resultsContainer.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function formatMarkdown(text) {
    // Simple markdown-like formatting
    let html = text
        .replace(/^### (.*?)$/gm, '<h4>$1</h4>')
        .replace(/^## (.*?)$/gm, '<h3>$1</h3>')
        .replace(/^# (.*?)$/gm, '<h2>$1</h2>')
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/`(.*?)`/g, '<code>$1</code>')
        .replace(/\n\n/g, '</p><p>')
        .replace(/^\s*[-*] (.*?)$/gm, '<li>$1</li>')
        .replace(/(<li>.*<\/li>)/s, '<ul>$1</ul>');
    
    html = '<p>' + html + '</p>';
    return html;
}

function showStatus(type, message) {
    formStatus.textContent = message;
    formStatus.className = `status-box ${type}`;
    formStatus.style.display = 'block';
}

function showToast(message, type = 'info') {
    toast.textContent = message;
    toast.className = `toast ${type}`;
    
    setTimeout(() => {
        toast.classList.add('hidden');
    }, 3000);
    
    setTimeout(() => {
        toast.classList.remove('hidden');
    }, 3100);
}

// ============================================
// History Management
// ============================================

async function loadHistory() {
    try {
        const response = await fetch('/api/analyses');
        if (!response.ok) throw new Error('Failed to load history');
        
        const data = await response.json();
        displayHistory(data.analyses);
        
    } catch (error) {
        console.error('Error loading history:', error);
        historyContainer.innerHTML = '<div class="empty-state"><p>Error loading history</p></div>';
    }
}

function displayHistory(analyses) {
    if (analyses.length === 0) {
        historyContainer.innerHTML = '<div class="empty-state"><p>📋 No analyses yet</p></div>';
        return;
    }
    
    historyContainer.innerHTML = analyses.map(analysis => `
        <div class="history-item" onclick="loadAnalysisResult('${analysis.analysis_id}')">
            <div class="history-item-header">
                <div>
                    <div class="history-topic">${escapeHtml(analysis.topic)}</div>
                    <div class="history-time">${new Date(analysis.timestamp).toLocaleString()}</div>
                </div>
                <span class="status-badge ${analysis.status === 'completed' ? 'completed' : 'failed'}">
                    ${analysis.status}
                </span>
            </div>
        </div>
    `).join('');
}

async function loadAnalysisResult(analysisId) {
    try {
        const response = await fetch(`/api/results/${analysisId}`);
        if (!response.ok) throw new Error('Failed to load result');
        
        const result = await response.json();
        state.currentResults = result;
        state.currentAnalysisId = analysisId;
        
        showSection('home');
        displayResults(result);
        
        // Update status
        updateStatusPanel(result.status, analysisId);
        
    } catch (error) {
        console.error('Error loading result:', error);
        showToast('Failed to load analysis', 'error');
    }
}

// ============================================
// Export & Share
// ============================================

function downloadResults() {
    if (!state.currentResults) {
        showToast('No results to download', 'error');
        return;
    }
    
    const content = generateReportMarkdown(state.currentResults);
    const blob = new Blob([content], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `analysis_${state.currentAnalysisId}.md`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    
    showToast('Report downloaded!', 'success');
}

function generateReportMarkdown(result) {
    return `# Market Search Analysis Report

## Topic
${result.topic}

## Analysis ID
${result.analysis_id}

## Timestamp
${result.timestamp}

## Status
${result.status}

## Technical Insights

${result.technical_insights || 'No technical insights available'}

## UI/UX Recommendations

${result.ui_recommendations || 'No UI recommendations available'}

---
Generated by Market Search Agents
`;
}

function shareResults() {
    if (!state.currentResults) {
        showToast('No results to share', 'error');
        return;
    }
    
    const analysisId = state.currentAnalysisId;
    const text = `Check out this market analysis on "${state.currentResults.topic}" - Analysis ID: ${analysisId}`;
    
    if (navigator.share) {
        navigator.share({
            title: 'Market Search Analysis',
            text: text
        });
    } else {
        // Fallback: copy to clipboard
        const url = `${window.location.origin}?analysis=${analysisId}`;
        navigator.clipboard.writeText(url).then(() => {
            showToast('Analysis link copied to clipboard!', 'success');
        });
    }
}

// ============================================
// UI Navigation
// ============================================

function showSection(sectionId) {
    // Hide all sections
    document.querySelectorAll('.section').forEach(section => {
        section.classList.remove('active');
    });
    
    // Show selected section
    const section = document.getElementById(sectionId);
    if (section) {
        section.classList.add('active');
    }
    
    // Update nav links
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
    });
    event?.target?.classList?.add('active');
    
    // Load history when switching to history section
    if (sectionId === 'history') {
        loadHistory();
    }
}

function clearResults() {
    resultsContainer.style.display = 'none';
    state.currentAnalysisId = null;
    state.currentResults = null;
    stopPolling();
    showStatus('info', '🔄 Ready for new analysis');
}

// ============================================
// Utilities
// ============================================

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// ============================================
// Initialization
// ============================================

async function initializePage() {
    console.log('Initializing Market Search Agents...');
    
    try {
        // Check API health
        const healthResponse = await fetch('/health');
        if (healthResponse.ok) {
            console.log('API is healthy');
        }
    } catch (error) {
        console.warn('API health check failed:', error);
    }
    
    // Load history on startup
    loadHistory();
}
