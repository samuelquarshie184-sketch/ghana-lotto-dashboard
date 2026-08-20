// Probability Analysis JavaScript
let currentFilter = '';
let charts = {};

document.addEventListener('DOMContentLoaded', () => {
    loadProbability();
});

async function loadProbability() {
    const drawType = document.getElementById('drawTypeFilter').value;
    currentFilter = drawType;
    
    try {
        const params = drawType ? `?draw_type=${encodeURIComponent(drawType)}` : '';
        const response = await fetch(`/api/probability-summary${params}`);
        const data = await response.json();
        
        if (data.error) {
            showError(data.error);
            return;
        }
        
        updateSummary(data);
        renderHotNumbers(data.frequency);
        renderColdNumbers(data.frequency);
        renderOverdueNumbers(data.gaps);
        renderTopPairs(data.pairs);
        renderTrends(data.trends);
        renderDrawTypeBreakdown(data.draw_types_available);
        renderFrequencyChart(data.frequency);
        
    } catch (error) {
        console.error('Error loading probability:', error);
        showError('Failed to load probability data');
    }
}

function updateSummary(data) {
    document.getElementById('totalDraws').textContent = data.total_draws.toLocaleString();
    
    if (data.date_range.earliest && data.date_range.latest) {
        document.getElementById('dateRange').textContent = 
            `${data.date_range.latest} - ${data.date_range.earliest}`;
    }
    
    if (data.frequency.average_probability) {
        const pct = (data.frequency.average_probability * 100).toFixed(2);
        document.getElementById('avgProbability').textContent = `${pct}%`;
    }
}

function renderHotNumbers(freqData) {
    const container = document.getElementById('hotNumbers');
    if (!freqData.hot_numbers || freqData.hot_numbers.length === 0) {
        container.innerHTML = '<p class="empty-text">No data available</p>';
        return;
    }
    
    container.innerHTML = freqData.hot_numbers.map(item => `
        <div class="number-ball hot">
            ${item.number}
            <span class="ball-count">${item.appearances}× (${item.percentage}%)</span>
        </div>
    `).join('');
}

function renderColdNumbers(freqData) {
    const container = document.getElementById('coldNumbers');
    if (!freqData.cold_numbers || freqData.cold_numbers.length === 0) {
        container.innerHTML = '<p class="empty-text">No data available</p>';
        return;
    }
    
    container.innerHTML = freqData.cold_numbers.map(item => `
        <div class="number-ball cold">
            ${item.number}
            <span class="ball-count">${item.appearances}× (${item.percentage}%)</span>
        </div>
    `).join('');
}

function renderOverdueNumbers(gapData) {
    const container = document.getElementById('overdueNumbers');
    if (!gapData.most_overdue || gapData.most_overdue.length === 0) {
        container.innerHTML = '<p class="empty-text">No data available</p>';
        return;
    }
    
    container.innerHTML = gapData.most_overdue.map((item, idx) => `
        <div class="overdue-item">
            <span class="overdue-rank">#${idx + 1}</span>
            <div class="overdue-number">${item.number}</div>
            <div class="overdue-gap">
                <strong>${item.gap}</strong> draws since last appearance
                <div class="overdue-gap-bar">
                    <div class="overdue-gap-fill" style="width:${Math.min(item.overdue_factor * 33, 100)}%"></div>
                </div>
                <small>Expected: ${item.expected_gap} draws | Factor: ${item.overdue_factor}×</small>
            </div>
        </div>
    `).join('');
}

function renderTopPairs(pairData) {
    const container = document.getElementById('topPairs');
    if (!pairData.pairs || pairData.pairs.length === 0) {
        container.innerHTML = '<p class="empty-text">No data available</p>';
        return;
    }
    
    container.innerHTML = pairData.pairs.slice(0, 20).map(item => `
        <div class="pair-item">
            <div class="pair-numbers">
                <span class="ball-small">${item.number1}</span>
                <span class="ball-small">${item.number2}</span>
            </div>
            <span class="pair-count">${item.co_occurrences}× (${item.percentage}%)</span>
        </div>
    `).join('');
}

function renderTrends(trendData) {
    const upContainer = document.getElementById('trendingUp');
    const downContainer = document.getElementById('trendingDown');
    
    if (trendData.last_30) {
        upContainer.innerHTML = trendData.last_30.top_trending_up.slice(0, 10).map(item => `
            <div class="number-ball trend-up">
                ${item.number}
                <span class="ball-count">+${(item.trend * 100).toFixed(2)}%</span>
            </div>
        `).join('');
        
        downContainer.innerHTML = trendData.last_30.top_trending_down.slice(0, 10).map(item => `
            <div class="number-ball trend-down">
                ${item.number}
                <span class="ball-count">${(item.trend * 100).toFixed(2)}%</span>
            </div>
        `).join('');
    }
}

function renderDrawTypeBreakdown(drawTypes) {
    const container = document.getElementById('drawTypeBreakdown');
    if (!drawTypes || drawTypes.length === 0) {
        container.innerHTML = '<p class="empty-text">No draw types available</p>';
        return;
    }
    
    container.innerHTML = `
        <div class="draw-type-list">
            ${drawTypes.map(type => `
                <div class="draw-type-item">
                    <span class="draw-type-name">${type}</span>
                    <button class="filter-btn secondary" onclick="filterByType('${type}')">Analyze</button>
                </div>
            `).join('')}
        </div>
    `;
}

function renderFrequencyChart(freqData) {
    const ctx = document.getElementById('frequencyChart').getContext('2d');
    
    if (charts.frequency) {
        charts.frequency.destroy();
    }
    
    const sorted = [...freqData.numbers].sort((a, b) => a.number - b.number);
    
    charts.frequency = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: sorted.map(n => n.number),
            datasets: [{
                label: 'Appearances',
                data: sorted.map(n => n.appearances),
                backgroundColor: sorted.map(n => {
                    const ratio = n.appearances / Math.max(...sorted.map(x => x.appearances));
                    return `rgba(${Math.round(99 + ratio * 150)}, ${Math.round(102 - ratio * 50)}, ${Math.round(241 - ratio * 100)}, 0.8)`;
                }),
                borderRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: (ctx) => `Number ${ctx.label}: ${ctx.raw} appearances (${(sorted[ctx.dataIndex].probability * 100).toFixed(3)}%)`
                    }
                }
            },
            scales: {
                x: {
                    ticks: { 
                        color: '#64748b', 
                        font: { size: 7 },
                        maxRotation: 0,
                        callback: function(val, idx) {
                            return idx % 5 === 0 ? this.getLabelForValue(val) : '';
                        }
                    },
                    grid: { display: false }
                },
                y: {
                    ticks: { color: '#64748b' },
                    grid: { color: 'rgba(148,163,184,0.06)' }
                }
            }
        }
    });
}

function filterByType(drawType) {
    document.getElementById('drawTypeFilter').value = drawType;
    loadProbability();
}

function loadAllDrawTypes() {
    document.getElementById('drawTypeFilter').value = '';
    loadProbability();
}

function showError(message) {
    const containers = ['hotNumbers', 'coldNumbers', 'overdueNumbers', 'topPairs', 'trendingUp', 'trendingDown'];
    containers.forEach(id => {
        const el = document.getElementById(id);
        if (el) el.innerHTML = `<p class="error-text">${message}</p>`;
    });
}
