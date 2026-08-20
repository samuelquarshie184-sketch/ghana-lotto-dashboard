/**
 * Ghana Lotto Analytics — Alert System
 * Browser notifications + loud sound alerts for pattern detection
 */

// ═══ Audio Context (Web Audio API) ═══
let audioCtx = null;

function getAudioContext() {
    if (!audioCtx) {
        audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    }
    if (audioCtx.state === 'suspended') {
        audioCtx.resume();
    }
    return audioCtx;
}

// ═══ Sound Generators ═══
// Each function generates a different alert sound using Web Audio API oscillators

function playAlarm(volume = 0.8) {
    const ctx = getAudioContext();
    const now = ctx.currentTime;
    
    // Loud alternating tone alarm
    for (let i = 0; i < 6; i++) {
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.connect(gain);
        gain.connect(ctx.destination);
        
        osc.type = 'square';
        osc.frequency.value = i % 2 === 0 ? 880 : 660;
        gain.gain.setValueAtTime(volume, now + i * 0.2);
        gain.gain.exponentialRampToValueAtTime(0.01, now + i * 0.2 + 0.18);
        
        osc.start(now + i * 0.2);
        osc.stop(now + i * 0.2 + 0.19);
    }
}

function playChime(volume = 0.8) {
    const ctx = getAudioContext();
    const now = ctx.currentTime;
    const notes = [523.25, 659.25, 783.99, 1046.50]; // C5, E5, G5, C6
    
    notes.forEach((freq, i) => {
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.connect(gain);
        gain.connect(ctx.destination);
        
        osc.type = 'sine';
        osc.frequency.value = freq;
        gain.gain.setValueAtTime(volume * 0.6, now + i * 0.15);
        gain.gain.exponentialRampToValueAtTime(0.01, now + i * 0.15 + 0.5);
        
        osc.start(now + i * 0.15);
        osc.stop(now + i * 0.15 + 0.5);
    });
}

function playSiren(volume = 0.8) {
    const ctx = getAudioContext();
    const now = ctx.currentTime;
    
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.connect(gain);
    gain.connect(ctx.destination);
    
    osc.type = 'sawtooth';
    gain.gain.setValueAtTime(volume * 0.5, now);
    
    // Siren sweep up and down
    for (let i = 0; i < 4; i++) {
        osc.frequency.setValueAtTime(400, now + i * 0.5);
        osc.frequency.linearRampToValueAtTime(900, now + i * 0.5 + 0.25);
        osc.frequency.linearRampToValueAtTime(400, now + i * 0.5 + 0.5);
    }
    
    gain.gain.exponentialRampToValueAtTime(0.01, now + 2);
    osc.start(now);
    osc.stop(now + 2);
}

function playBeep(volume = 0.8) {
    const ctx = getAudioContext();
    const now = ctx.currentTime;
    
    for (let i = 0; i < 4; i++) {
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.connect(gain);
        gain.connect(ctx.destination);
        
        osc.type = 'square';
        osc.frequency.value = 1000;
        gain.gain.setValueAtTime(volume, now + i * 0.3);
        gain.gain.exponentialRampToValueAtTime(0.01, now + i * 0.3 + 0.15);
        
        osc.start(now + i * 0.3);
        osc.stop(now + i * 0.3 + 0.16);
    }
}

function playDrum(volume = 0.8) {
    const ctx = getAudioContext();
    const now = ctx.currentTime;
    
    // Drum roll with increasing intensity
    for (let i = 0; i < 12; i++) {
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.connect(gain);
        gain.connect(ctx.destination);
        
        osc.type = 'sine';
        osc.frequency.setValueAtTime(150 - i * 5, now + i * 0.08);
        osc.frequency.exponentialRampToValueAtTime(50, now + i * 0.08 + 0.1);
        
        const vol = volume * (0.3 + (i / 12) * 0.7);
        gain.gain.setValueAtTime(vol, now + i * 0.08);
        gain.gain.exponentialRampToValueAtTime(0.01, now + i * 0.08 + 0.1);
        
        osc.start(now + i * 0.08);
        osc.stop(now + i * 0.08 + 0.1);
    }
    
    // Final crash
    const noise = ctx.createOscillator();
    const noiseGain = ctx.createGain();
    noise.connect(noiseGain);
    noiseGain.connect(ctx.destination);
    noise.type = 'sawtooth';
    noise.frequency.value = 200;
    noiseGain.gain.setValueAtTime(volume, now + 1);
    noiseGain.gain.exponentialRampToValueAtTime(0.01, now + 1.5);
    noise.start(now + 1);
    noise.stop(now + 1.5);
}

// ═══ Sound Router ═══
const soundFunctions = {
    'alarm': playAlarm,
    'chime': playChime,
    'siren': playSiren,
    'beep': playBeep,
    'drum': playDrum
};

function playAlertSound() {
    const soundType = document.getElementById('alertSound')?.value || 'alarm';
    const volume = (parseInt(document.getElementById('alertVolume')?.value || 80)) / 100;
    const repeat = parseInt(document.getElementById('alertRepeat')?.value || 3);
    
    const playFn = soundFunctions[soundType] || playAlarm;
    
    if (repeat === 0) {
        // Play until dismissed
        playFn(volume);
        window._alertSoundInterval = setInterval(() => playFn(volume), 2500);
    } else {
        for (let i = 0; i < repeat; i++) {
            setTimeout(() => playFn(volume), i * 2500);
        }
    }
}

function stopAlertSound() {
    if (window._alertSoundInterval) {
        clearInterval(window._alertSoundInterval);
        window._alertSoundInterval = null;
    }
}

// ═══ Test Functions ═══
function testSound() {
    playAlertSound();
    document.getElementById('soundStatus').textContent = '✅ Sound enabled & tested!';
    document.getElementById('soundStatus').style.color = 'var(--accent-green)';
}

function previewSound() {
    const volume = (parseInt(document.getElementById('alertVolume').value)) / 100;
    const soundType = document.getElementById('alertSound').value;
    (soundFunctions[soundType] || playAlarm)(volume);
}

// ═══ Notification Permission ═══
function requestNotificationPermission() {
    if ('Notification' in window) {
        Notification.requestPermission().then(permission => {
            updateNotifStatus();
            if (permission === 'granted') {
                new Notification('🔔 Alerts Enabled!', {
                    body: 'Ghana Lotto Analytics will notify you of patterns.',
                    icon: '/static/icons/icon-192.png'
                });
            }
        });
    } else {
        document.getElementById('notifStatus').textContent = '❌ Not supported in this browser';
        document.getElementById('notifStatus').style.color = 'var(--accent-red)';
    }
}

function updateNotifStatus() {
    const el = document.getElementById('notifStatus');
    if (!('Notification' in window)) {
        el.textContent = '❌ Not supported';
        el.style.color = 'var(--accent-red)';
    } else if (Notification.permission === 'granted') {
        el.textContent = '✅ Enabled';
        el.style.color = 'var(--accent-green)';
    } else if (Notification.permission === 'denied') {
        el.textContent = '❌ Blocked — enable in browser settings';
        el.style.color = 'var(--accent-red)';
    } else {
        el.textContent = '⏳ Not yet enabled';
        el.style.color = 'var(--accent-gold)';
    }
}

function showBrowserNotification(title, body) {
    if ('Notification' in window && Notification.permission === 'granted') {
        const notif = new Notification(title, {
            body: body,
            icon: '/static/icons/icon-192.png',
            badge: '/static/icons/icon-192.png',
            tag: 'ghana-lotto-alert',
            requireInteraction: true,
            vibrate: [200, 100, 200, 100, 200]
        });
        notif.onclick = () => {
            window.focus();
            notif.close();
        };
    }
}

// ═══ Alert Overlay ═══
function showAlertOverlay(icon, title, message, numbers) {
    const overlay = document.getElementById('alertOverlay');
    document.getElementById('alertModalIcon').textContent = icon;
    document.getElementById('alertModalTitle').textContent = title;
    document.getElementById('alertModalMessage').textContent = message;
    
    const numsContainer = document.getElementById('alertModalNumbers');
    if (numbers && numbers.length > 0) {
        numsContainer.innerHTML = numbers.map(n => 
            `<span class="ball ball-animate" style="animation-delay:${Math.random()*0.3}s">${n}</span>`
        ).join('');
    } else {
        numsContainer.innerHTML = '';
    }
    
    overlay.classList.add('active');
    
    // Play sound
    playAlertSound();
    
    // Vibrate on mobile
    if (navigator.vibrate) {
        navigator.vibrate([300, 100, 300, 100, 300]);
    }
}

function dismissAlert() {
    document.getElementById('alertOverlay').classList.remove('active');
    stopAlertSound();
}

// ═══ Alert Log ═══
let alertLogEntries = [];

function addAlertToLog(icon, title, message, time) {
    const log = document.getElementById('alertLog');
    
    // Remove empty state
    const empty = log.querySelector('.empty-state');
    if (empty) empty.remove();
    
    const entry = document.createElement('div');
    entry.className = 'alert-log-entry';
    entry.innerHTML = `
        <span class="alert-log-icon">${icon}</span>
        <div class="alert-log-content">
            <strong>${title}</strong>
            <p>${message}</p>
        </div>
        <span class="alert-log-time">${time}</span>
    `;
    
    log.insertBefore(entry, log.firstChild);
    alertLogEntries.unshift({ icon, title, message, time });
    
    document.getElementById('alertCount').textContent = `${alertLogEntries.length} alert${alertLogEntries.length !== 1 ? 's' : ''}`;
}

function clearAlertLog() {
    const log = document.getElementById('alertLog');
    log.innerHTML = `
        <div class="empty-state">
            <div class="empty-icon">🔕</div>
            <p>No alerts yet. Click "Scan Now" to check for patterns.</p>
        </div>
    `;
    alertLogEntries = [];
    document.getElementById('alertCount').textContent = '0 alerts';
}

// ═══ Pattern Scanning ═══
async function runPatternScan() {
    const scanBtn = event?.target;
    if (scanBtn) {
        scanBtn.disabled = true;
        scanBtn.textContent = '🔄 Scanning...';
    }
    
    try {
        const results = await scanForPatterns();
        results.forEach(result => {
            if (result.triggered) {
                addAlertToLog(result.icon, result.title, result.message, result.time);
                showBrowserNotification(`${result.icon} ${result.title}`, result.message);
            }
        });
        
        const triggered = results.filter(r => r.triggered);
        if (triggered.length > 0) {
            // Show the most significant alert
            showAlertOverlay(
                triggered[0].icon,
                triggered[0].title,
                triggered[0].message,
                triggered[0].numbers || []
            );
        } else {
            addAlertToLog('✅', 'Scan Complete', 'No patterns detected matching your rules.', new Date().toLocaleTimeString());
        }
    } catch(err) {
        console.error('Scan error:', err);
    } finally {
        if (scanBtn) {
            scanBtn.disabled = false;
            scanBtn.textContent = '🔍 Scan Now';
        }
    }
}

async function scanForPatterns() {
    const results = [];
    const now = new Date().toLocaleTimeString();
    
    // Fetch all needed data
    const [streaksResp, overdueResp, freqResp, pairsResp] = await Promise.all([
        fetch('/api/streaks'),
        fetch('/api/overdue?top=20'),
        fetch('/api/expected-frequency'),
        fetch('/api/pairs?top=50')
    ]);
    
    const streaksData = await streaksResp.json();
    const overdueData = await overdueResp.json();
    const freqData = await freqResp.json();
    const pairsData = await pairsResp.json();
    
    // Rule 1: Hot Streak
    if (document.getElementById('rule_hot_streak')?.checked) {
        const minStreak = parseInt(document.getElementById('hot_streak_min')?.value || 3);
        const hotStreaks = streaksData.active_streaks.filter(s => s.streak >= minStreak);
        
        if (hotStreaks.length > 0) {
            const nums = hotStreaks.map(s => s.number);
            results.push({
                triggered: true,
                icon: '🔥',
                title: 'Hot Streak Detected!',
                message: `${nums.length} number(s) on active streaks of ${minStreak}+ draws: ${nums.join(', ')}`,
                numbers: nums,
                time: now
            });
        } else {
            results.push({ triggered: false });
        }
    }
    
    // Rule 2: Overdue Numbers
    if (document.getElementById('rule_overdue')?.checked) {
        const minGap = parseInt(document.getElementById('overdue_min')?.value || 50);
        const overdueNums = overdueData.data.filter(d => d.gap >= minGap);
        
        if (overdueNums.length > 0) {
            const nums = overdueNums.map(d => d.number);
            results.push({
                triggered: true,
                icon: '⏳',
                title: 'Overdue Numbers Alert!',
                message: `${nums.length} number(s) haven't appeared in ${minGap}+ draws: ${nums.slice(0, 10).join(', ')}${nums.length > 10 ? '...' : ''}`,
                numbers: nums.slice(0, 10),
                time: now
            });
        } else {
            results.push({ triggered: false });
        }
    }
    
    // Rule 3: Frequency Spike
    if (document.getElementById('rule_frequency_spike')?.checked) {
        const thresholdPct = parseInt(document.getElementById('freq_spike_pct')?.value || 30);
        const expected = freqData.expected_frequency;
        const threshold = expected * (1 + thresholdPct / 100);
        
        // Get actual frequencies
        const freqResp = await fetch('/api/frequency');
        const actualFreq = await freqResp.json();
        const spiked = actualFreq.data.filter(d => d.count > threshold).slice(0, 10);
        
        if (spiked.length > 0) {
            const nums = spiked.map(d => d.number);
            results.push({
                triggered: true,
                icon: '📈',
                title: 'Frequency Spike!',
                message: `${nums.length} number(s) exceed ${thresholdPct}% above expected (${Math.round(expected)}): ${nums.join(', ')}`,
                numbers: nums,
                time: now
            });
        } else {
            results.push({ triggered: false });
        }
    }
    
    // Rule 4: Pair Pattern
    if (document.getElementById('rule_pair_pattern')?.checked) {
        const minPairs = parseInt(document.getElementById('pair_min')?.value || 5);
        const strongPairs = pairsData.data.filter(p => p.count >= minPairs).slice(0, 5);
        
        if (strongPairs.length > 0) {
            const pairStrs = strongPairs.map(p => `${p.number1}-${p.number2} (${p.count}×)`);
            const allNums = [...new Set(strongPairs.flatMap(p => [p.number1, p.number2]))];
            results.push({
                triggered: true,
                icon: '🔗',
                title: 'Strong Pair Pattern!',
                message: `Pairs appearing ${minPairs}+ times: ${pairStrs.join(', ')}`,
                numbers: allNums.slice(0, 6),
                time: now
            });
        } else {
            results.push({ triggered: false });
        }
    }
    
    // Rule 5: Watch Numbers
    if (document.getElementById('rule_watch_number')?.checked) {
        const watchInput = document.getElementById('watch_numbers')?.value || '';
        const watchNums = watchInput.split(/[,\s]+/).map(n => parseInt(n.trim())).filter(n => !isNaN(n) && n >= 1 && n <= 90);
        
        if (watchNums.length > 0) {
            // Check if any watched number appeared in recent draws
            const drawsResp = await fetch('/api/draws?limit=5');
            const drawsData = await drawsResp.json();
            
            const matches = [];
            for (const draw of drawsData.data) {
                const nums = draw.numbers.split(',').map(n => parseInt(n.trim()));
                const found = watchNums.filter(n => nums.includes(n));
                if (found.length > 0) {
                    matches.push({ date: draw.draw_date, numbers: found });
                }
            }
            
            if (matches.length > 0) {
                const allFound = [...new Set(matches.flatMap(m => m.numbers))];
                results.push({
                    triggered: true,
                    icon: '👁️',
                    title: 'Watched Number Appeared!',
                    message: `Your numbers appeared in ${matches.length} recent draws: ${allFound.join(', ')}`,
                    numbers: allFound,
                    time: now
                });
            } else {
                results.push({ triggered: false });
            }
        }
    }
    
    return results;
}

function testAllAlerts() {
    showAlertOverlay('🧪', 'Test Alert!', 'This is a test alert to verify sound and notifications are working.', [7, 14, 21, 42, 77]);
    showBrowserNotification('🧪 Test Alert', 'If you see this, notifications are working!');
}

// ═══ Save/Load Rules ═══
function saveAlertRules() {
    const rules = {};
    document.querySelectorAll('.alert-rule input[type="checkbox"]').forEach(cb => {
        rules[cb.id] = cb.checked;
    });
    rules['hot_streak_min'] = document.getElementById('hot_streak_min')?.value;
    rules['overdue_min'] = document.getElementById('overdue_min')?.value;
    rules['freq_spike_pct'] = document.getElementById('freq_spike_pct')?.value;
    rules['pair_min'] = document.getElementById('pair_min')?.value;
    rules['watch_numbers'] = document.getElementById('watch_numbers')?.value;
    rules['alertSound'] = document.getElementById('alertSound')?.value;
    rules['alertVolume'] = document.getElementById('alertVolume')?.value;
    rules['alertRepeat'] = document.getElementById('alertRepeat')?.value;
    rules['autoScanInterval'] = document.getElementById('autoScanInterval')?.value;
    
    localStorage.setItem('ghana_lotto_alerts', JSON.stringify(rules));
    
    // Show confirmation
    const btn = event?.target;
    if (btn) {
        const orig = btn.textContent;
        btn.textContent = '✅ Saved!';
        setTimeout(() => btn.textContent = orig, 2000);
    }
    
    // Setup auto-scan
    setupAutoScan();
}

function loadAlertRules() {
    const saved = localStorage.getItem('ghana_lotto_alerts');
    if (!saved) return;
    
    const rules = JSON.parse(saved);
    Object.keys(rules).forEach(key => {
        const el = document.getElementById(key);
        if (el) {
            if (el.type === 'checkbox') el.checked = rules[key];
            else el.value = rules[key];
        }
    });
    
    // Update volume label
    const volLabel = document.getElementById('volLabel');
    if (volLabel && rules['alertVolume']) {
        volLabel.textContent = rules['alertVolume'] + '%';
    }
}

function setupAutoScan() {
    if (window._autoScanInterval) {
        clearInterval(window._autoScanInterval);
    }
    
    const interval = parseInt(document.getElementById('autoScanInterval')?.value || 0);
    if (interval > 0) {
        window._autoScanInterval = setInterval(runPatternScan, interval * 1000);
    }
}

// ═══ Initialize ═══
document.addEventListener('DOMContentLoaded', () => {
    updateNotifStatus();
    loadAlertRules();
    setupAutoScan();
});
