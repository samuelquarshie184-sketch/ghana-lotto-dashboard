/**
 * ML Patterns Page JavaScript
 * Loads and displays pattern detection results
 */

document.addEventListener('DOMContentLoaded', async () => {
    try {
        const response = await fetch('/api/ml-patterns');
        const data = await response.json();
        
        renderStrongPairs(data.consecutive_pairs);
        renderDrawTypePatterns(data.draw_type_patterns);
        renderDayOfWeekPatterns(data.day_of_week_patterns);
        renderNumberStreaks(data.number_streaks);
        
    } catch (error) {
        console.error('Error loading ML patterns:', error);
        document.querySelectorAll('.card > div:not(.card-header)').forEach(el => {
            el.innerHTML = '<p class="error">Failed to load pattern data</p>';
        });
    }
});

function renderStrongPairs(data) {
    const container = document.getElementById('strongPairs');
    
    if (!data || !data.strong_pairs || data.strong_pairs.length === 0) {
        container.innerHTML = '<p class="empty">No strong pairs found</p>';
        return;
    }
    
    let html = `
        <div class="pattern-stats">
            <div class="stat-item">
                <div class="stat-value">${data.total_draws_analyzed}</div>
                <div class="stat-label">Draws Analyzed</div>
            </div>
            <div class="stat-item">
                <div class="stat-value">${data.expected_pair_frequency}×</div>
                <div class="stat-label">Expected Pair Frequency</div>
            </div>
            <div class="stat-item">
                <div class="stat-value">${data.strong_pairs.length}</div>
                <div class="stat-label">Strong Pairs Found</div>
            </div>
        </div>
        <div class="pairs-grid">
    `;
    
    data.strong_pairs.forEach(pair => {
        html += `
            <div class="pair-card">
                <div class="pair-numbers">
                    <span class="pair-number">${pair.number1}</span>
                    <span class="pair-separator">+</span>
                    <span class="pair-number">${pair.number2}</span>
                </div>
                <div class="pair-stats">
                    <div class="pair-actual">${pair.actual}× actual</div>
                    <div class="pair-expected">${pair.expected}× expected</div>
                    <div class="pair-ratio">${pair.ratio}× stronger</div>
                </div>
            </div>
        `;
    });
    
    html += '</div>';
    container.innerHTML = html;
}

function renderDrawTypePatterns(data) {
    const container = document.getElementById('drawTypePatterns');
    
    if (!data || Object.keys(data).length === 0) {
        container.innerHTML = '<p class="empty">No draw type patterns found</p>';
        return;
    }
    
    let html = '<div class="pattern-list">';
    
    for (const [drawType, patterns] of Object.entries(data)) {
        if (patterns.overrepresented && patterns.overrepresented.length > 0) {
            html += `
                <div class="pattern-group">
                    <h3>${drawType}</h3>
                    <div class="pattern-count">Total Draws: ${patterns.total_draws}</div>
                    <div class="number-list">
                        <strong>Overrepresented:</strong>
                        ${patterns.overrepresented.map(p => `
                            <span class="number-tag" title="Appeared ${p.actual}× (expected ${p.expected}×)">
                                ${p.number} <span class="number-ratio">${p.ratio}×</span>
                            </span>
                        `).join('')}
                    </div>
                </div>
            `;
        }
    }
    
    html += '</div>';
    container.innerHTML = html;
}

function renderDayOfWeekPatterns(data) {
    const container = document.getElementById('dayOfWeekPatterns');
    
    if (!data || Object.keys(data).length === 0) {
        container.innerHTML = '<p class="empty">No day of week patterns found</p>';
        return;
    }
    
    let html = '<div class="pattern-list">';
    
    const dayOrder = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
    
    for (const day of dayOrder) {
        if (!data[day]) continue;
        const patterns = data[day];
        
        if (patterns.overrepresented && patterns.overrepresented.length > 0) {
            html += `
                <div class="pattern-group">
                    <h3>${day}</h3>
                    <div class="pattern-count">Total Draws: ${patterns.total_draws}</div>
                    <div class="number-list">
                        <strong>Overrepresented:</strong>
                        ${patterns.overrepresented.map(p => `
                            <span class="number-tag" title="Appeared ${p.actual}× (expected ${p.expected}×)">
                                ${p.number} <span class="number-ratio">${p.ratio}×</span>
                            </span>
                        `).join('')}
                    </div>
                </div>
            `;
        }
    }
    
    html += '</div>';
    container.innerHTML = html;
}

function renderNumberStreaks(data) {
    const container = document.getElementById('numberStreaks');
    
    if (!data || !data.long_streaks || data.long_streaks.length === 0) {
        container.innerHTML = '<p class="empty">No significant streaks found</p>';
        return;
    }
    
    let html = `
        <div class="pattern-stats">
            <div class="stat-item">
                <div class="stat-value">${data.total_draws}</div>
                <div class="stat-label">Total Draws</div>
            </div>
            <div class="stat-item">
                <div class="stat-value">${data.expected_max_streak}</div>
                <div class="stat-label">Expected Max Streak</div>
            </div>
            <div class="stat-item">
                <div class="stat-value">${data.long_streaks.length}</div>
                <div class="stat-label">Long Streaks Found</div>
            </div>
        </div>
        <div class="streak-list">
    `;
    
    data.long_streaks.forEach(streak => {
        html += `
            <div class="streak-item">
                <div class="streak-number">${streak.number}</div>
                <div class="streak-info">
                    <div class="streak-actual">${streak.max_streak} consecutive draws</div>
                    <div class="streak-expected">Expected: ${streak.expected} draws</div>
                </div>
            </div>
        `;
    });
    
    html += '</div>';
    container.innerHTML = html;
}
