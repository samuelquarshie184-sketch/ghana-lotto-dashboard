/**
 * Ghana Lotto Historical Analytics Dashboard
 * Main JavaScript — Dashboard Interactions & Charts
 */

// ─── Global State ────────────────────────────────────────────────────────────

let currentFilters = {
    startDate: null,
    endDate: null,
    drawName: null
};

let charts = {};

// ─── Initialization ─────────────────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', () => {
    loadDashboard();
    loadDrawNames();
    setDefaultPeriod();
});

function setDefaultPeriod() {
    // Set default period to "All Time"
    document.getElementById('filterPeriod').value = '';
}

// ─── Load Full Dashboard ─────────────────────────────────────────────────────

async function loadDashboard() {
    await Promise.all([
        loadSummary(),
        loadFrequency(),
        loadGaps(),
        loadHotCold(),
        loadOverdue(),
        loadPairs(),
        loadDayOfWeek(),
        loadTicker()
    ]);
}

// ─── Summary ─────────────────────────────────────────────────────────────────

async function loadSummary() {
    try {
        const resp = await fetch(buildApiUrl('/api/summary'));
        const data = await resp.json();

        animateValue('totalDraws', data.summary.total_draws);
        document.getElementById('dateRange').textContent = 
            data.summary.earliest_date && data.summary.latest_date
                ? `${data.summary.earliest_date} — ${data.summary.latest_date}`
                : 'N/A';
        animateValue('uniqueNumbers', data.summary.unique_numbers);
        document.getElementById('drawTypes').textContent = data.summary.draw_types.length;
    } catch (err) {
        console.error('Error loading summary:', err);
    }
}

function animateValue(elementId, target) {
    const el = document.getElementById(elementId);
    const duration = 800;
    const start = 0;
    const startTime = performance.now();

    function update(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3); // easeOutCubic
        const current = Math.round(start + (target - start) * eased);
        el.textContent = current.toLocaleString();
        if (progress < 1) requestAnimationFrame(update);
    }

    requestAnimationFrame(update);
}

// ─── Frequency ───────────────────────────────────────────────────────────────

async function loadFrequency() {
    try {
        const resp = await fetch(buildApiUrl('/api/frequency'));
        const data = await resp.json();

        renderHeatmap(data.data);
        renderFrequencyChart(data.data);
    } catch (err) {
        console.error('Error loading frequency:', err);
    }
}

function renderHeatmap(freqData) {
    const container = document.getElementById('heatmapContainer');
    const maxCount = Math.max(...freqData.map(d => d.count));
    const minCount = Math.min(...freqData.filter(d => d.count > 0).map(d => d.count));

    container.innerHTML = '';

    for (let i = 1; i <= 90; i++) {
        const item = freqData.find(d => d.number === i);
        const count = item ? item.count : 0;
        const ratio = maxCount > 0 ? count / maxCount : 0;

        const cell = document.createElement('div');
        cell.className = 'heatmap-cell';

        // Color gradient from cold blue to hot gold/red
        let r, g, b;
        if (ratio < 0.33) {
            r = Math.round(30 + ratio * 3 * 70);
            g = Math.round(40 + ratio * 3 * 60);
            b = Math.round(80 + ratio * 3 * 120);
        } else if (ratio < 0.66) {
            const t = (ratio - 0.33) * 3;
            r = Math.round(100 + t * 155);
            g = Math.round(100 + t * 91);
            b = Math.round(200 - t * 164);
        } else {
            const t = (ratio - 0.66) * 3;
            r = Math.round(255);
            g = Math.round(191 - t * 91);
            b = Math.round(36 - t * 36);
        }

        cell.style.background = `rgb(${r}, ${g}, ${b})`;
        cell.style.color = ratio > 0.5 ? '#000' : '#fff';
        cell.innerHTML = `${i}<div class="tooltip">Number ${i}: ${count} draws</div>`;
        cell.style.animationDelay = `${i * 10}ms`;

        container.appendChild(cell);
    }
}

function renderFrequencyChart(freqData) {
    const ctx = document.getElementById('frequencyChart').getContext('2d');

    if (charts.frequency) charts.frequency.destroy();

    // Sort by number
    const sorted = [...freqData].sort((a, b) => a.number - b.number);

    charts.frequency = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: sorted.map(d => d.number),
            datasets: [{
                data: sorted.map(d => d.count),
                backgroundColor: sorted.map(d => {
                    const ratio = d.count / Math.max(...sorted.map(x => x.count));
                    return getHeatColor(ratio);
                }),
                borderRadius: 3,
                borderSkipped: false
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: {
                duration: 1200,
                easing: 'easeOutQuart'
            },
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: 'rgba(15, 15, 26, 0.95)',
                    titleColor: '#f1f5f9',
                    bodyColor: '#94a3b8',
                    borderColor: 'rgba(148, 163, 184, 0.2)',
                    borderWidth: 1,
                    cornerRadius: 8,
                    padding: 12
                }
            },
            scales: {
                x: {
                    ticks: { 
                        color: '#64748b', 
                        font: { size: 8, family: 'JetBrains Mono' },
                        maxRotation: 0,
                        callback: function(val, idx) {
                            return idx % 5 === 0 ? this.getLabelForValue(val) : '';
                        }
                    },
                    grid: { display: false }
                },
                y: {
                    ticks: { color: '#64748b', font: { size: 10 } },
                    grid: { color: 'rgba(148, 163, 184, 0.06)' }
                }
            }
        }
    });
}

function getHeatColor(ratio) {
    const r = Math.round(50 + ratio * 205);
    const g = Math.round(60 + ratio * 130);
    const b = Math.round(180 - ratio * 140);
    return `rgba(${r}, ${g}, ${b}, 0.85)`;
}

// ─── Hot & Cold Numbers ─────────────────────────────────────────────────────

async function loadHotCold() {
    try {
        const resp = await fetch(buildApiUrl('/api/hot-cold'));
        const data = await resp.json();

        renderNumberBalls('hotNumbers', data.hot, 'hot');
        renderNumberBalls('coldNumbers', data.cold, 'cold');
    } catch (err) {
        console.error('Error loading hot/cold:', err);
    }
}

function renderNumberBalls(containerId, numbers, type) {
    const container = document.getElementById(containerId);
    container.innerHTML = '';

    numbers.forEach((item, idx) => {
        const ball = document.createElement('div');
        ball.className = `number-ball ${type}`;
        ball.style.animationDelay = `${idx * 80}ms`;
        ball.innerHTML = `
            ${item.number}
            <span class="ball-count">${item.count}×</span>
        `;
        ball.title = `Number ${item.number}: appeared ${item.count} times`;
        container.appendChild(ball);
    });
}

// ─── Gaps ────────────────────────────────────────────────────────────────────

async function loadGaps() {
    try {
        const resp = await fetch(buildApiUrl('/api/gaps'));
        const data = await resp.json();

        renderGapChart(data.data);
    } catch (err) {
        console.error('Error loading gaps:', err);
    }
}

function renderGapChart(gapData) {
    const ctx = document.getElementById('gapChart').getContext('2d');

    if (charts.gap) charts.gap.destroy();

    const sorted = [...gapData].sort((a, b) => a.number - b.number);

    charts.gap = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: sorted.map(d => d.number),
            datasets: [{
                data: sorted.map(d => d.gap),
                backgroundColor: sorted.map(d => {
                    const maxGap = Math.max(...sorted.map(x => x.gap));
                    const ratio = maxGap > 0 ? d.gap / maxGap : 0;
                    return `rgba(248, 113, 113, ${0.2 + ratio * 0.7})`;
                }),
                borderRadius: 3,
                borderSkipped: false
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: {
                duration: 1500,
                easing: 'easeOutQuart'
            },
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: 'rgba(15, 15, 26, 0.95)',
                    titleColor: '#f1f5f9',
                    bodyColor: '#94a3b8',
                    borderColor: 'rgba(148, 163, 184, 0.2)',
                    borderWidth: 1,
                    callbacks: {
                        label: (ctx) => `${ctx.parsed.y} draws since last appearance`
                    }
                }
            },
            scales: {
                x: {
                    ticks: {
                        color: '#64748b',
                        font: { size: 8, family: 'JetBrains Mono' },
                        maxRotation: 0,
                        callback: function(val, idx) {
                            return idx % 5 === 0 ? this.getLabelForValue(val) : '';
                        }
                    },
                    grid: { display: false }
                },
                y: {
                    ticks: { color: '#64748b', font: { size: 10 } },
                    grid: { color: 'rgba(148, 163, 184, 0.06)' }
                }
            }
        }
    });
}

// ─── Overdue ─────────────────────────────────────────────────────────────────

async function loadOverdue() {
    try {
        const resp = await fetch(buildApiUrl('/api/overdue'));
        const data = await resp.json();

        renderOverdueList(data.data);
    } catch (err) {
        console.error('Error loading overdue:', err);
    }
}

function renderOverdueList(overdueData) {
    const container = document.getElementById('overdueList');
    const maxGap = overdueData.length > 0 ? overdueData[0].gap : 1;
    container.innerHTML = '';

    overdueData.forEach((item, idx) => {
        const el = document.createElement('div');
        el.className = 'overdue-item';
        el.style.animationDelay = `${idx * 50}ms`;
        const gapPercent = Math.round((item.gap / maxGap) * 100);

        el.innerHTML = `
            <span class="overdue-rank">${idx + 1}</span>
            <div class="overdue-number">${item.number}</div>
            <div class="overdue-gap">
                ${item.gap} draws since last appearance
                <div class="overdue-gap-bar">
                    <div class="overdue-gap-fill" style="width: ${gapPercent}%"></div>
                </div>
            </div>
        `;
        container.appendChild(el);
    });
}

// ─── Pairs ───────────────────────────────────────────────────────────────────

async function loadPairs() {
    try {
        const resp = await fetch(buildApiUrl('/api/pairs&top=10'));
        const data = await resp.json();

        renderPairsList(data.data);
    } catch (err) {
        console.error('Error loading pairs:', err);
    }
}

function renderPairsList(pairsData) {
    const container = document.getElementById('pairsList');
    container.innerHTML = '';

    pairsData.forEach((pair, idx) => {
        const el = document.createElement('div');
        el.className = 'pair-item';
        el.style.animationDelay = `${idx * 40}ms`;

        el.innerHTML = `
            <div class="pair-numbers">
                <span class="ball-small">${pair.number1}</span>
                <span class="ball-small">${pair.number2}</span>
            </div>
            <span class="pair-count">${pair.count}×</span>
        `;
        container.appendChild(el);
    });
}

// ─── Day of Week ─────────────────────────────────────────────────────────────

async function loadDayOfWeek() {
    try {
        const resp = await fetch('/api/day-of-week');
        const data = await resp.json();

        renderDayOfWeekChart(data.data);
    } catch (err) {
        console.error('Error loading day of week:', err);
    }
}

function renderDayOfWeekChart(dayData) {
    const ctx = document.getElementById('dayOfWeekChart').getContext('2d');

    if (charts.dayOfWeek) charts.dayOfWeek.destroy();

    const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
    const dayLabels = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
    const counts = days.map(d => {
        const dayNumbers = dayData[d] || {};
        return Object.values(dayNumbers).reduce((sum, v) => sum + v, 0);
    });

    charts.dayOfWeek = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: dayLabels,
            datasets: [{
                data: counts,
                backgroundColor: [
                    '#6366f1', '#8b5cf6', '#a78bfa',
                    '#22d3ee', '#34d399', '#fbbf24', '#f472b6'
                ],
                borderWidth: 0,
                hoverOffset: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: {
                animateRotate: true,
                duration: 1200,
                easing: 'easeOutQuart'
            },
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#94a3b8',
                        padding: 16,
                        font: { size: 11 }
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(15, 15, 26, 0.95)',
                    titleColor: '#f1f5f9',
                    bodyColor: '#94a3b8',
                    borderColor: 'rgba(148, 163, 184, 0.2)',
                    borderWidth: 1
                }
            },
            cutout: '60%'
        }
    });
}

// ─── Ticker ──────────────────────────────────────────────────────────────────

async function loadTicker() {
    try {
        const resp = await fetch('/api/draws?limit=10');
        const data = await resp.json();
        renderTicker(data.data);
    } catch (err) {
        console.error('Error loading ticker:', err);
    }
}

function renderTicker(draws) {
    const track = document.getElementById('tickerTrack');
    if (!draws || draws.length === 0) {
        track.innerHTML = '<div class="ticker-item">No draws available</div>';
        return;
    }

    // Duplicate items for seamless scroll
    const items = [...draws, ...draws];
    track.innerHTML = items.map(draw => {
        const nums = draw.numbers.split(',').map(n => 
            `<span class="ticker-ball">${n.trim()}</span>`
        ).join('');

        return `
            <div class="ticker-item">
                <span class="ticker-date">${draw.draw_date}</span>
                <span class="ticker-numbers">${nums}</span>
            </div>
        `;
    }).join('');
}

// ─── Filter Logic ────────────────────────────────────────────────────────────

async function loadDrawNames() {
    try {
        const resp = await fetch('/api/draw-names');
        const data = await resp.json();
        const select = document.getElementById('filterDrawType');

        data.data.forEach(name => {
            const opt = document.createElement('option');
            opt.value = name;
            opt.textContent = name;
            select.appendChild(opt);
        });
    } catch (err) {
        console.error('Error loading draw names:', err);
    }
}

function applyFilters() {
    const start = document.getElementById('filterStart').value;
    const end = document.getElementById('filterEnd').value;
    const drawType = document.getElementById('filterDrawType').value;
    const period = document.getElementById('filterPeriod').value;

    if (period) {
        const endDate = new Date();
        const startDate = new Date();
        startDate.setDate(startDate.getDate() - parseInt(period));
        currentFilters.startDate = startDate.toISOString().split('T')[0];
        currentFilters.endDate = endDate.toISOString().split('T')[0];
    } else {
        currentFilters.startDate = start || null;
        currentFilters.endDate = end || null;
    }

    currentFilters.drawName = drawType || null;

    // Reload all dashboard components with filters
    loadDashboard();
}

function clearFilters() {
    document.getElementById('filterStart').value = '';
    document.getElementById('filterEnd').value = '';
    document.getElementById('filterDrawType').value = '';
    document.getElementById('filterPeriod').value = '';
    currentFilters = { startDate: null, endDate: null, drawName: null };
    loadDashboard();
}

function buildApiUrl(base) {
    const params = new URLSearchParams();
    if (currentFilters.startDate) params.set('start_date', currentFilters.startDate);
    if (currentFilters.endDate) params.set('end_date', currentFilters.endDate);
    if (currentFilters.drawName) params.set('draw_name', currentFilters.drawName);

    const queryString = params.toString();
    const separator = base.includes('?') ? '&' : '?';
    return queryString ? `${base}${separator}${queryString}` : base;
}
