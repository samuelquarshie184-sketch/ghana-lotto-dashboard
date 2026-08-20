// Result Verification Tracker
document.addEventListener('DOMContentLoaded', () => {
    loadAll();
    // Set default target date to tomorrow
    const tomorrow = new Date();
    tomorrow.setDate(tomorrow.getDate() + 1);
    document.getElementById('targetDate').value = tomorrow.toISOString().split('T')[0];
});

async function loadAll() {
    await Promise.all([
        loadAccuracySummary(),
        loadPendingPicks(),
        loadCheckedResults(),
        loadMethodStats()
    ]);
}

async function loadAccuracySummary() {
    try {
        const resp = await fetch('/api/prediction-stats/summary');
        const data = await resp.json();
        document.getElementById('totalChecked').textContent = data.total_checked || 0;
        document.getElementById('hitRate').textContent = (data.accuracy_pct || 0) + '%';
        document.getElementById('partialRate').textContent = (data.partial_rate_pct || 0) + '%';
        
        // Calculate avg matches from by_method
        if (data.by_method && data.by_method.length > 0) {
            let totalMatches = 0, totalChecked = 0;
            data.by_method.forEach(m => {
                totalMatches += m.avg_matches * m.total;
                totalChecked += m.total;
            });
            const avg = totalChecked > 0 ? (totalMatches / totalChecked).toFixed(2) : 0;
            document.getElementById('avgMatches').textContent = avg;
        }
    } catch(err) {
        console.error('Error loading summary:', err);
    }
}

async function loadPendingPicks() {
    try {
        const resp = await fetch('/api/prediction-stats/pending');
        const data = await resp.json();
        const tbody = document.getElementById('pendingBody');
        document.getElementById('pendingCount').textContent = `${(data.data || []).length} pending`;
        
        if (!data.data || data.data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="loading-cell">No pending picks</td></tr>';
            return;
        }
        
        tbody.innerHTML = data.data.map(p => `
            <tr>
                <td><strong>#${p.id}</strong></td>
                <td>${p.draw_date}</td>
                <td><span class="draw-badge">${p.draw_name}</span></td>
                <td>${p.method}</td>
                <td class="numbers-cell">${p.predicted_numbers.split(',').map(n => `<span class="ball-small">${n.trim()}</span>`).join('')}</td>
                <td>${p.created_at ? p.created_at.split('T')[0] : ''}</td>
            </tr>
        `).join('');
    } catch(err) {
        console.error('Error loading pending:', err);
    }
}

async function loadCheckedResults() {
    try {
        const resp = await fetch('/api/prediction-stats/checked');
        const data = await resp.json();
        const tbody = document.getElementById('checkedBody');
        
        if (!data.data || data.data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="loading-cell">No checked results yet</td></tr>';
            return;
        }
        
        tbody.innerHTML = data.data.map(p => {
            const statusClass = p.status === 'hit' ? 'status-hit' : 
                               p.status === 'partial' ? 'status-partial' : 'status-miss';
            return `
            <tr>
                <td><strong>#${p.id}</strong></td>
                <td>${p.draw_date}</td>
                <td class="numbers-cell">${p.predicted_numbers.split(',').map(n => `<span class="ball-small">${n.trim()}</span>`).join('')}</td>
                <td class="numbers-cell">${p.actual_numbers.split(',').map(n => `<span class="ball-small">${n.trim()}</span>`).join('')}</td>
                <td><strong>${p.matches}</strong>/5</td>
                <td><span class="status-badge ${statusClass}">${p.status.toUpperCase()}</span></td>
            </tr>
        `}).join('');
    } catch(err) {
        console.error('Error loading checked:', err);
    }
}

async function loadMethodStats() {
    try {
        const resp = await fetch('/api/prediction-stats/summary');
        const data = await resp.json();
        const tbody = document.getElementById('methodBody');
        
        if (!data.by_method || data.by_method.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="loading-cell">No data yet</td></tr>';
            return;
        }
        
        tbody.innerHTML = data.by_method.map(m => `
            <tr>
                <td><strong>${m.method}</strong></td>
                <td>${m.total}</td>
                <td>${m.hits}</td>
                <td>${m.partial}</td>
                <td>${m.misses}</td>
                <td>${m.avg_matches}</td>
            </tr>
        `).join('');
    } catch(err) {
        console.error('Error loading method stats:', err);
    }
}

async function recordPick(event) {
    event.preventDefault();
    const msg = document.getElementById('recordMsg');
    
    const numbers = [1,2,3,4,5].map(i => parseInt(document.getElementById(`pick${i}`).value));
    
    // Validate
    if (new Set(numbers).size !== 5) {
        msg.textContent = ' All 5 numbers must be unique';
        msg.className = 'form-message error';
        msg.style.display = 'block';
        return;
    }
    for (const n of numbers) {
        if (isNaN(n) || n < 1 || n > 90) {
            msg.textContent = '❌ All numbers must be 1-90';
            msg.className = 'form-message error';
            msg.style.display = 'block';
            return;
        }
    }
    
    const payload = {
        draw_date: document.getElementById('targetDate').value,
        draw_name: document.getElementById('targetDrawName').value,
        method: document.getElementById('pickMethod').value,
        predicted_numbers: numbers
    };
    
    try {
        const resp = await fetch('/api/prediction-stats/record', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const data = await resp.json();
        
        if (data.success) {
            msg.textContent = `✅ Pick recorded! ID: #${data.id}`;
            msg.className = 'form-message success';
            msg.style.display = 'block';
            document.getElementById('recordForm').reset();
            // Reset date to tomorrow
            const tomorrow = new Date();
            tomorrow.setDate(tomorrow.getDate() + 1);
            document.getElementById('targetDate').value = tomorrow.toISOString().split('T')[0];
            loadAll();
        } else {
            msg.textContent = '❌ ' + (data.error || 'Failed to record');
            msg.className = 'form-message error';
            msg.style.display = 'block';
        }
    } catch(err) {
        msg.textContent = '❌ Network error';
        msg.className = 'form-message error';
        msg.style.display = 'block';
    }
}

async function checkResult(event) {
    event.preventDefault();
    const msg = document.getElementById('checkMsg');
    
    const payload = {
        prediction_id: parseInt(document.getElementById('checkPickId').value),
        actual_numbers: document.getElementById('actualNumbers').value
    };
    
    try {
        const resp = await fetch('/api/prediction-stats/check', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const data = await resp.json();
        
        if (data.success) {
            const r = data.result;
            msg.innerHTML = `✅ Checked! <strong>${r.matches}/5 matches</strong> — Status: <strong>${r.status.toUpperCase()}</strong>`;
            msg.className = 'form-message success';
            msg.style.display = 'block';
            document.getElementById('checkForm').reset();
            loadAll();
        } else {
            msg.textContent = '❌ ' + (data.error || 'Failed to check');
            msg.className = 'form-message error';
            msg.style.display = 'block';
        }
    } catch(err) {
        msg.textContent = '❌ Network error';
        msg.className = 'form-message error';
        msg.style.display = 'block';
    }
}
