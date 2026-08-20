/**
 * Live Sync Engine - Synchronizes all dashboard pages
 * Auto-fetches latest draws from 590mobile.com.gh
 * Polls at configurable intervals (default 30s)
 * Shared across all pages via global GHANALOTTO object
 */

(function() {
    // Global sync state
    window.GHANALOTTO = {
        latestDraw: null,
        allDraws: [],
        lastSyncTime: null,
        syncInterval: null,
        syncIntervalMs: 30000, // Default 30 seconds (configurable)
        isSyncing: false,
        newDrawCallback: null,
        listeners: [],
        paused: false
    };

    // ─── Event System ───────────────────────────────────────────
    function on(event, callback) {
        if (!window.GHANALOTTO.listeners[event]) {
            window.GHANALOTTO.listeners[event] = [];
        }
        window.GHANALOTTO.listeners[event].push(callback);
    }

    function emit(event, data) {
        const handlers = window.GHANALOTTO.listeners[event] || [];
        handlers.forEach(cb => {
            try { cb(data); } catch(e) { console.error('Sync handler error:', e); }
        });
    }

    // ─── Fetch Latest Draw ──────────────────────────────────────
    async function fetchLatestDraw() {
        try {
            const resp = await fetch('/api/live-feed/latest');
            if (!resp.ok) return null;
            const data = await resp.json();
            return data.draw;
        } catch(err) {
            console.warn('[LiveSync] Failed to fetch latest:', err);
            return null;
        }
    }

    // ─── Fetch All Draws ────────────────────────────────────────
    async function fetchAllDraws(limit = 200) {
        try {
            const resp = await fetch(`/api/draws?limit=${limit}`);
            if (!resp.ok) return [];
            const data = await resp.json();
            return data.data || [];
        } catch(err) {
            console.warn('[LiveSync] Failed to fetch all draws:', err);
            return [];
        }
    }

    // ─── Fetch Full Sync Data ───────────────────────────────────
    async function fetchFullSync() {
        try {
            const resp = await fetch('/api/live-feed/full-sync');
            if (!resp.ok) return null;
            return await resp.json();
        } catch(err) {
            console.warn('[LiveSync] Full sync failed:', err);
            return null;
        }
    }

    // ─── Detect New Draw ────────────────────────────────────────
    function isNewDraw(draw) {
        if (!window.GHANALOTTO.latestDraw) return true;
        const lastKey = `${window.GHANALOTTO.latestDraw.draw_date}-${window.GHANALOTTO.latestDraw.draw_name}`;
        const newKey = `${draw.draw_date}-${draw.draw_name}`;
        return newKey !== lastKey;
    }

    // ─── Main Sync Function ─────────────────────────────────────
    async function sync() {
        if (window.GHANALOTTO.isSyncing || window.GHANALOTTO.paused) return;
        
        window.GHANALOTTO.isSyncing = true;
        emit('sync-start', null);

        try {
            // Fetch full sync data
            const syncData = await fetchFullSync();
            
            if (syncData && syncData.draws) {
                const oldLatest = window.GHANALOTTO.latestDraw;
                
                // Update state
                window.GHANALOTTO.allDraws = syncData.draws;
                window.GHANALOTTO.latestDraw = syncData.draws[0] || null;
                window.GHANALOTTO.lastSyncTime = new Date();
                window.GHANALOTTO.totalDraws = syncData.total;
                
                // Detect new draw
                if (syncData.draws.length > 0) {
                    if (isNewDraw(syncData.draws[0])) {
                        emit('new-draw', syncData.draws[0]);
                    }
                }
                
                // Emit data update
                emit('data-update', {
                    draws: syncData.draws,
                    latest: syncData.draws[0],
                    total: syncData.total,
                    newDraw: oldLatest && syncData.draws[0] && 
                             (syncData.draws[0].draw_date !== oldLatest.draw_date || 
                              syncData.draws[0].draw_name !== oldLatest.draw_name)
                });
            }
            
            emit('sync-complete', null);
        } catch(err) {
            emit('sync-error', err);
        } finally {
            window.GHANALOTTO.isSyncing = false;
        }
    }

    // ── Start Polling ──────────────────────────────────────────
    function startPolling(intervalMs = null) {
        if (intervalMs) {
            window.GHANALOTTO.syncIntervalMs = intervalMs;
        }
        stopPolling();
        
        // Initial sync
        sync();
        
        // Poll at interval
        window.GHANALOTTO.syncInterval = setInterval(sync, window.GHANALOTTO.syncIntervalMs);
        
        console.log(`[LiveSync] Started polling every ${window.GHANALOTTO.syncIntervalMs}ms`);
    }

    function stopPolling() {
        if (window.GHANALOTTO.syncInterval) {
            clearInterval(window.GHANALOTTO.syncInterval);
            window.GHANALOTTO.syncInterval = null;
        }
    }

    function setPollInterval(ms) {
        window.GHANALOTTO.syncIntervalMs = ms;
        if (window.GHANALOTTO.syncInterval) {
            startPolling(ms); // Restart with new interval
        }
    }

    // ─── Manual Refresh ─────────────────────────────────────────
    function refresh() {
        return sync();
    }

    // ─── Pause/Resume ───────────────────────────────────────────
    function pause() {
        window.GHANALOTTO.paused = true;
    }

    function resume() {
        window.GHANALOTTO.paused = false;
        sync(); // Sync immediately on resume
    }

    // ─── Public API ─────────────────────────────────────────────
    window.GHANALOTTO_SYNC = {
        start: startPolling,
        stop: stopPolling,
        refresh: refresh,
        pause: pause,
        resume: resume,
        setInterval: setPollInterval,
        on: on,
        getState: () => ({
            latestDraw: window.GHANALOTTO.latestDraw,
            allDraws: window.GHANALOTTO.allDraws,
            lastSyncTime: window.GHANALOTTO.lastSyncTime,
            totalDraws: window.GHANALOTTO.totalDraws,
            isSyncing: window.GHANALOTTO.isSyncing
        })
    };

    // ─── Auto-start on page load ────────────────────────────────
    document.addEventListener('DOMContentLoaded', () => {
        // Read interval from data attribute if set on body
        const body = document.body;
        const interval = body.getAttribute('data-sync-interval');
        if (interval) {
            window.GHANALOTTO.syncIntervalMs = parseInt(interval);
        }
        startPolling();
    });

    console.log('[LiveSync] Engine loaded');
})();
