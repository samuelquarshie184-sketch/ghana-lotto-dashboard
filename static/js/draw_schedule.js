/**
 * Draw Schedule & Reminders
 * Shows upcoming draws with countdown timers
 */

// Ghana NLA Draw Schedule
const DRAW_SCHEDULE = {
    'Monday Special': { day: 1, time: '19:00', name: 'Monday Special' },
    'Lucky Tuesday': { day: 2, time: '16:00', name: 'Lucky Tuesday' },
    'Fortune Tuesday': { day: 2, time: '19:00', name: 'Fortune Tuesday' },
    'Mid Week': { day: 3, time: '16:00', name: 'Mid Week' },
    'Wednesday Weekly': { day: 3, time: '19:00', name: 'Wednesday Weekly' },
    'Thursday Bonus': { day: 4, time: '19:00', name: 'Thursday Bonus' },
    'Friday Bonanza': { day: 5, time: '19:00', name: 'Friday Bonanza' },
    'National Weekly': { day: 6, time: '16:00', name: 'National Weekly' },
    'Super Jackpot': { day: 0, time: '19:00', name: 'Super Jackpot (Sunday)' }
};

const DAY_NAMES = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];

function getNextDraws(count = 7) {
    const now = new Date();
    const upcoming = [];
    
    // Check next 7 days
    for (let i = 0; i < 7; i++) {
        const checkDate = new Date(now);
        checkDate.setDate(now.getDate() + i);
        const dayOfWeek = checkDate.getDay();
        
        // Find all draws for this day
        for (const [drawName, schedule] of Object.entries(DRAW_SCHEDULE)) {
            if (schedule.day === dayOfWeek) {
                const drawTime = new Date(checkDate);
                const [hours, minutes] = schedule.time.split(':');
                drawTime.setHours(parseInt(hours), parseInt(minutes), 0, 0);
                
                // Only include future draws
                if (drawTime > now) {
                    upcoming.push({
                        name: drawName,
                        date: drawTime,
                        day: DAY_NAMES[dayOfWeek],
                        time: schedule.time,
                        hoursUntil: Math.floor((drawTime - now) / (1000 * 60 * 60)),
                        minutesUntil: Math.floor((drawTime - now) / (1000 * 60)) % 60
                    });
                }
            }
        }
    }
    
    // Sort by date and return top N
    upcoming.sort((a, b) => a.date - b.date);
    return upcoming.slice(0, count);
}

function formatCountdown(draw) {
    const now = new Date();
    const diff = draw.date - now;
    
    if (diff <= 0) {
        return 'Drawing now!';
    }
    
    const hours = Math.floor(diff / (1000 * 60 * 60));
    const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
    const seconds = Math.floor((diff % (1000 * 60)) / 1000);
    
    if (hours > 24) {
        const days = Math.floor(hours / 24);
        return `${days}d ${hours % 24}h`;
    } else if (hours > 0) {
        return `${hours}h ${minutes}m ${seconds}s`;
    } else if (minutes > 0) {
        return `${minutes}m ${seconds}s`;
    } else {
        return `${seconds}s`;
    }
}

function renderDrawReminders(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;
    
    const upcoming = getNextDraws(5);
    
    if (upcoming.length === 0) {
        container.innerHTML = '<p class="empty-text">No upcoming draws scheduled</p>';
        return;
    }
    
    container.innerHTML = `
        <div class="draw-schedule-list">
            ${upcoming.map(draw => `
                <div class="draw-schedule-item ${draw.hoursUntil < 1 ? 'urgent' : ''}">
                    <div class="draw-schedule-info">
                        <div class="draw-schedule-name">${draw.name}</div>
                        <div class="draw-schedule-time">${draw.day} at ${draw.time}</div>
                    </div>
                    <div class="draw-schedule-countdown" data-draw-date="${draw.date.toISOString()}">
                        ${formatCountdown(draw)}
                    </div>
                </div>
            `).join('')}
        </div>
    `;
    
    // Start countdown updates
    startCountdownUpdates();
}

let countdownInterval = null;

function startCountdownUpdates() {
    if (countdownInterval) return;
    
    countdownInterval = setInterval(() => {
        document.querySelectorAll('.draw-schedule-countdown').forEach(el => {
            const drawDate = new Date(el.dataset.drawDate);
            const now = new Date();
            const diff = drawDate - now;
            
            if (diff <= 0) {
                el.textContent = 'Drawing now!';
                el.classList.add('drawing-now');
            } else {
                const hours = Math.floor(diff / (1000 * 60 * 60));
                const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
                const seconds = Math.floor((diff % (1000 * 60)) / 1000);
                
                if (hours > 24) {
                    const days = Math.floor(hours / 24);
                    el.textContent = `${days}d ${hours % 24}h`;
                } else if (hours > 0) {
                    el.textContent = `${hours}h ${minutes}m`;
                } else if (minutes > 0) {
                    el.textContent = `${minutes}m ${seconds}s`;
                } else {
                    el.textContent = `${seconds}s`;
                }
            }
        });
    }, 1000);
}

// Auto-render on page load
document.addEventListener('DOMContentLoaded', () => {
    const container = document.getElementById('drawReminders');
    if (container) {
        renderDrawReminders('drawReminders');
    }
});
