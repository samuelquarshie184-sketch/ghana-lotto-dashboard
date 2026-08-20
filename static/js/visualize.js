/**
 * Ghana Lotto Analytics — Advanced Visualizations
 * Network Graph, Number Wheel, Animated Timeline, Radar, Bubble Map
 */

let networkInstance = null;
let timelineInterval = null;
let timelineData = [];
let timelineIndex = 0;
let charts = {};

document.addEventListener('DOMContentLoaded', () => {
    loadNetwork();
});

// ═══ Tab Switching ═══
function switchTab(tab) {
    document.querySelectorAll('.viz-tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.viz-panel').forEach(p => p.classList.remove('active'));
    document.querySelector(`[data-tab="${tab}"]`).classList.add('active');
    document.getElementById(`panel-${tab}`).classList.add('active');

    // Load data for the selected tab
    switch(tab) {
        case 'network': loadNetwork(); break;
        case 'wheel': updateWheel(); break;
        case 'timeline': loadTimeline(); break;
        case 'radar': updateRadar(); break;
        case 'bubble': updateBubble(); break;
    }
}

// ═══════════════════════════════════════════════════════════════════
// 1. NETWORK GRAPH (vis-network)
// ═══════════════════════════════════════════════════════════════════

async function loadNetwork() {
    const container = document.getElementById('networkGraph');
    container.innerHTML = '<div class="loading-pulse">Loading network data...</div>';

    const topN = document.getElementById('networkTopN')?.value || 30;
    const threshold = document.getElementById('networkThreshold')?.value || 3;

    try {
        const [pairsResp, freqResp, gapsResp] = await Promise.all([
            fetch(`/api/pairs?top=200`),
            fetch('/api/frequency'),
            fetch('/api/gaps')
        ]);

        const pairsData = await pairsResp.json();
        const freqData = await freqResp.json();
        const gapsData = await gapsResp.json();

        buildNetwork(pairsData.data, freqData.data, gapsData.data, parseInt(threshold), parseInt(topN));
    } catch(err) {
        container.innerHTML = `<p class="error-text">Error loading network: ${err.message}</p>`;
    }
}

function buildNetwork(pairs, frequencies, gaps, threshold, topN) {
    const container = document.getElementById('networkGraph');

    // Get top N most frequent numbers
    const freqMap = {};
    frequencies.forEach(f => freqMap[f.number] = f.count);
    const gapMap = {};
    gaps.forEach(g => gapMap[g.number] = g.gap);

    const sortedFreq = [...frequencies].sort((a,b) => b.count - a.count).slice(0, topN);
    const topNumbers = new Set(sortedFreq.map(f => f.number));

    // Build nodes
    const maxFreq = Math.max(...sortedFreq.map(f => f.count));
    const minFreq = Math.min(...sortedFreq.map(f => f.count));

    const nodes = sortedFreq.map(f => {
        const ratio = (f.count - minFreq) / (maxFreq - minFreq || 1);
        const r = Math.round(30 + (1 - ratio) * 70);
        const g = Math.round(60 + ratio * 150);
        const b = Math.round(200 - ratio * 50);
        
        return {
            id: f.number,
            label: String(f.number),
            value: f.count,
            color: {
                background: `rgb(${r}, ${g}, ${b})`,
                border: `rgb(${r + 30}, ${g + 30}, ${b + 30})`,
                highlight: { background: '#fbbf24', border: '#f59e0b' }
            },
            font: { color: '#fff', size: 14, face: 'JetBrains Mono', bold: '700' },
            shape: 'dot',
            title: `Number ${f.number}\nFrequency: ${f.count}\nGap: ${gapMap[f.number] || 0}`,
            borderWidth: 2
        };
    });

    // Build edges from pairs
    const filteredPairs = pairs.filter(p => 
        topNumbers.has(p.number1) && topNumbers.has(p.number2) && p.count >= threshold
    );

    const maxPairCount = filteredPairs.length > 0 ? filteredPairs[0].count : 1;

    const edges = filteredPairs.map(p => {
        const strength = p.count / maxPairCount;
        return {
            from: p.number1,
            to: p.number2,
            value: p.count,
            width: 1 + strength * 6,
            color: {
                color: `rgba(99, 102, 241, ${0.2 + strength * 0.6})`,
                highlight: '#fbbf24'
            },
            title: `${p.number1} & ${p.number2}: appeared together ${p.count} times`,
            smooth: { type: 'continuous' }
        };
    });

    const data = { nodes: new vis.DataSet(nodes), edges: new vis.DataSet(edges) };

    const options = {
        physics: {
            stabilization: { iterations: 100 },
            barnesHut: {
                gravitationalConstant: -3000,
                springLength: 120,
                springConstant: 0.04
            }
        },
        interaction: {
            hover: true,
            tooltipDelay: 100,
            navigationButtons: false,
            keyboard: true
        },
        nodes: {
            scaling: { min: 15, max: 40 }
        },
        edges: {
            smooth: { type: 'continuous' }
        }
    };

    container.innerHTML = '';
    container.style.height = '500px';
    networkInstance = new vis.Network(container, data, options);

    // Click handler
    networkInstance.on('click', (params) => {
        if (params.nodes.length > 0) {
            const num = params.nodes[0];
            window.open(`/lookup?number=${num}`, '_blank');
        }
    });
}

function updateNetwork() {
    const threshold = document.getElementById('networkThreshold').value;
    document.getElementById('thresholdLabel').textContent = threshold;
    loadNetwork();
}

// ═══════════════════════════════════════════════════════════════════
// 2. NUMBER WHEEL (D3.js)
// ═══════════════════════════════════════════════════════════════════

async function updateWheel() {
    const container = document.getElementById('numberWheel');
    const colorBy = document.getElementById('wheelColorBy')?.value || 'frequency';

    try {
        const [freqResp, gapsResp] = await Promise.all([
            fetch('/api/frequency'),
            fetch('/api/gaps')
        ]);

        const freqData = await freqResp.json();
        const gapsData = await gapsResp.json();

        const gapMap = {};
        gapsData.data.forEach(g => gapMap[g.number] = g.gap);

        const data = freqData.data.map(f => ({
            number: f.number,
            frequency: f.count,
            gap: gapMap[f.number] || 0
        }));

        renderWheel(data, colorBy);
    } catch(err) {
        container.innerHTML = `<p class="error-text">Error: ${err.message}</p>`;
    }
}

function renderWheel(data, colorBy) {
    const container = document.getElementById('numberWheel');
    container.innerHTML = '';

    const width = Math.min(container.clientWidth || 700, 700);
    const height = width;
    const centerX = width / 2;
    const centerY = height / 2;
    const outerRadius = Math.min(width, height) / 2 - 30;
    const innerRadius = outerRadius - 60;

    const svg = d3.select(container)
        .append('svg')
        .attr('width', width)
        .attr('height', height);

    const maxFreq = Math.max(...data.map(d => d.frequency));
    const minFreq = Math.min(...data.filter(d => d.frequency > 0).map(d => d.frequency));
    const maxGap = Math.max(...data.map(d => d.gap));

    function getColor(d) {
        switch(colorBy) {
            case 'frequency': {
                const ratio = (d.frequency - minFreq) / (maxFreq - minFreq || 1);
                return d3.interpolateViridis(ratio);
            }
            case 'gap': {
                const ratio = d.gap / (maxGap || 1);
                return d3.interpolateRdYlGn(1 - ratio);
            }
            case 'odd-even':
                return d.number % 2 === 1 ? '#6366f1' : '#22d3ee';
            case 'decade': {
                const decade = Math.floor((d.number - 1) / 10);
                const colors = ['#6366f1', '#8b5cf6', '#a78bfa', '#22d3ee', '#34d399', '#fbbf24', '#f97316', '#f472b6', '#f87171'];
                return colors[decade % colors.length];
            }
            default: return '#6366f1';
        }
    }

    const angleScale = d3.scaleBand()
        .domain(data.map(d => d.number))
        .range([0, 2 * Math.PI])
        .padding(0.05);

    const radiusScale = d3.scaleLinear()
        .domain([minFreq, maxFreq])
        .range([innerRadius * 0.6, outerRadius]);

    const g = svg.append('g')
        .attr('transform', `translate(${centerX}, ${centerY})`);

    // Background circles
    [0.25, 0.5, 0.75, 1].forEach(r => {
        g.append('circle')
            .attr('r', outerRadius * r)
            .attr('fill', 'none')
            .attr('stroke', 'rgba(148,163,184,0.1)')
            .attr('stroke-dasharray', '4,4');
    });

    // Draw segments
    const arc = d3.arc()
        .innerRadius(d => radiusScale(d.frequency) - 40)
        .outerRadius(d => radiusScale(d.frequency))
        .startAngle(d => angleScale(d.number))
        .endAngle(d => angleScale(d.number) + angleScale.bandwidth());

    g.selectAll('.wheel-segment')
        .data(data)
        .enter()
        .append('path')
        .attr('class', 'wheel-segment')
        .attr('d', arc)
        .attr('fill', d => getColor(d))
        .attr('stroke', 'rgba(0,0,0,0.3)')
        .attr('stroke-width', 0.5)
        .style('cursor', 'pointer')
        .style('opacity', 0)
        .transition()
        .duration(800)
        .delay((d, i) => i * 10)
        .style('opacity', 0.85);

    // Add labels
    const labelRadius = outerRadius + 15;
    g.selectAll('.wheel-label')
        .data(data.filter((d, i) => i % 2 === 0))  // Every other number to reduce clutter
        .enter()
        .append('text')
        .attr('class', 'wheel-label')
        .attr('text-anchor', 'middle')
        .attr('dominant-baseline', 'middle')
        .attr('transform', d => {
            const angle = angleScale(d.number) + angleScale.bandwidth() / 2 - Math.PI / 2;
            const x = Math.cos(angle) * labelRadius;
            const y = Math.sin(angle) * labelRadius;
            return `translate(${x}, ${y})`;
        })
        .text(d => d.number)
        .attr('fill', '#94a3b8')
        .attr('font-size', '9px')
        .attr('font-family', 'JetBrains Mono');

    // Center text
    g.append('text')
        .attr('text-anchor', 'middle')
        .attr('dominant-baseline', 'middle')
        .attr('fill', '#f1f5f9')
        .attr('font-size', '14px')
        .attr('font-weight', '700')
        .text('1-90');

    g.append('text')
        .attr('text-anchor', 'middle')
        .attr('dominant-baseline', 'middle')
        .attr('y', 20)
        .attr('fill', '#64748b')
        .attr('font-size', '10px')
        .text(colorBy.toUpperCase());

    // Tooltip
    const tooltip = d3.select(container)
        .append('div')
        .attr('class', 'viz-tooltip')
        .style('opacity', 0)
        .style('position', 'absolute')
        .style('background', 'rgba(15,15,26,0.95)')
        .style('border', '1px solid rgba(148,163,184,0.3)')
        .style('padding', '8px 12px')
        .style('border-radius', '8px')
        .style('font-size', '12px')
        .style('color', '#f1f5f9')
        .style('pointer-events', 'none')
        .style('z-index', '100');

    g.selectAll('.wheel-segment')
        .on('mouseover', function(event, d) {
            d3.select(this).style('opacity', 1).attr('stroke-width', 2).attr('stroke', '#fbbf24');
            tooltip.transition().duration(200).style('opacity', 1);
            tooltip.html(`
                <strong>Number ${d.number}</strong><br>
                Frequency: ${d.frequency}<br>
                Gap: ${d.gap} draws
            `)
            .style('left', (event.offsetX + 10) + 'px')
            .style('top', (event.offsetY - 30) + 'px');
        })
        .on('mouseout', function() {
            d3.select(this).style('opacity', 0.85).attr('stroke-width', 0.5).attr('stroke', 'rgba(0,0,0,0.3)');
            tooltip.transition().duration(200).style('opacity', 0);
        })
        .on('click', (event, d) => {
            window.open(`/lookup?number=${d.number}`, '_blank');
        });
}

// ═══════════════════════════════════════════════════════════════════
// 3. ANIMATED TIMELINE
// ═══════════════════════════════════════════════════════════════════

async function loadTimeline() {
    const resp = await fetch('/api/draws?limit=500');
    const data = await resp.json();
    timelineData = data.data.reverse(); // oldest first
    timelineIndex = 0;

    document.getElementById('timelineTotal').textContent = timelineData.length;
    document.getElementById('timelineCounter').textContent = '0';
    document.getElementById('timelineHistory').innerHTML = '';
    showTimelineDraw(0);
}

function toggleTimeline() {
    const btn = document.getElementById('timelinePlayBtn');
    if (timelineInterval) {
        clearInterval(timelineInterval);
        timelineInterval = null;
        btn.textContent = '▶ Play';
    } else {
        const speed = parseInt(document.getElementById('timelineSpeed').value);
        btn.textContent = '⏸ Pause';
        timelineInterval = setInterval(() => {
            timelineIndex++;
            if (timelineIndex >= timelineData.length) {
                timelineIndex = 0;
                document.getElementById('timelineHistory').innerHTML = '';
            }
            showTimelineDraw(timelineIndex);
        }, speed);
    }
}

function resetTimeline() {
    if (timelineInterval) {
        clearInterval(timelineInterval);
        timelineInterval = null;
    }
    document.getElementById('timelinePlayBtn').textContent = '▶ Play';
    timelineIndex = 0;
    document.getElementById('timelineHistory').innerHTML = '';
    showTimelineDraw(0);
}

function showTimelineDraw(index) {
    if (index >= timelineData.length) return;

    const draw = timelineData[index];
    const highlight = parseInt(document.getElementById('timelineHighlight').value);
    const numbers = draw.numbers.split(',').map(n => parseInt(n.trim()));

    // Update current display
    document.getElementById('timelineDate').textContent = draw.draw_date;
    document.getElementById('timelineDrawName').textContent = draw.draw_name;
    document.getElementById('timelineCounter').textContent = index + 1;

    const progress = ((index + 1) / timelineData.length * 100);
    document.getElementById('timelineProgressBar').style.width = `${progress}%`;

    // Animate balls
    const ballsContainer = document.getElementById('timelineBalls');
    ballsContainer.innerHTML = numbers.map((n, i) => {
        const isHighlight = n === highlight;
        return `<span class="ball ball-animate ${isHighlight ? 'highlight' : ''}" 
                      style="animation-delay:${i * 0.1}s">${n}</span>`;
    }).join('');

    // Add to history
    const history = document.getElementById('timelineHistory');
    const historyItem = document.createElement('div');
    historyItem.className = 'timeline-history-item';
    historyItem.innerHTML = `
        <span class="th-date">${draw.draw_date}</span>
        <div class="th-balls">${numbers.map(n => 
            `<span class="ball-tiny ${n === highlight ? 'highlight' : ''}">${n}</span>`
        ).join('')}</div>
    `;
    history.insertBefore(historyItem, history.firstChild);

    // Keep only last 20 in history display
    while (history.children.length > 20) {
        history.removeChild(history.lastChild);
    }
}

// ═══════════════════════════════════════════════════════════════════
// 4. RADAR ANALYSIS
// ═══════════════════════════════════════════════════════════════════

async function updateRadar() {
    const nums = [
        parseInt(document.getElementById('radarNum1').value),
        parseInt(document.getElementById('radarNum2').value),
        parseInt(document.getElementById('radarNum3').value)
    ].filter(n => !isNaN(n) && n >= 1 && n <= 90);

    if (nums.length === 0) return;

    const [freqResp, gapsResp, historyPromises] = await Promise.all([
        fetch('/api/frequency'),
        fetch('/api/gaps'),
        Promise.all(nums.map(n => fetch(`/api/number/${n}`).then(r => r.json())))
    ]);

    const freqData = await freqResp.json();
    const gapsData = await gapsResp.json();

    const freqMap = {};
    freqData.data.forEach(f => freqMap[f.number] = f.count);
    const gapMap = {};
    gapsData.data.forEach(g => gapMap[g.number] = g.gap);

    const maxFreq = Math.max(...freqData.data.map(f => f.count));
    const maxGap = Math.max(...gapsData.data.map(g => g.gap));

    const colors = ['#6366f1', '#22d3ee', '#fbbf24'];
    const datasets = nums.map((num, idx) => {
        const freq = freqMap[num] || 0;
        const gap = gapMap[num] || 0;
        const history = historyPromises[idx];
        
        return {
            label: `Number ${num}`,
            data: [
                Math.round((freq / maxFreq) * 100),           // Frequency score
                Math.round((1 - gap / maxGap) * 100),         // Recency score
                history.total_appearances > 0 ? 
                    Math.round((1 - history.current_gap / (history.total_appearances * 0.3)) * 100) : 50, // Consistency
                num % 2 === 1 ? 70 : 50,                       // Odd/Even balance
                num <= 45 ? 60 : 70                            // High/Low balance
            ],
            borderColor: colors[idx],
            backgroundColor: colors[idx] + '33',
            borderWidth: 2,
            pointBackgroundColor: colors[idx],
            pointRadius: 4
        };
    });

    const ctx = document.getElementById('radarChart').getContext('2d');
    if (charts.radar) charts.radar.destroy();

    charts.radar = new Chart(ctx, {
        type: 'radar',
        data: {
            labels: ['Frequency', 'Recency', 'Consistency', 'Odd/Even', 'High/Low'],
            datasets: datasets
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: { color: '#94a3b8', padding: 16, font: { size: 12 } }
                }
            },
            scales: {
                r: {
                    beginAtZero: true,
                    max: 100,
                    ticks: { color: '#64748b', backdropColor: 'transparent' },
                    grid: { color: 'rgba(148,163,184,0.15)' },
                    angleLines: { color: 'rgba(148,163,184,0.15)' },
                    pointLabels: { color: '#94a3b8', font: { size: 12 } }
                }
            }
        }
    });
}

// ═══════════════════════════════════════════════════════════════════
// 5. BUBBLE MAP
// ═══════════════════════════════════════════════════════════════════

async function updateBubble() {
    const container = document.getElementById('bubbleMap');
    const sizeBy = document.getElementById('bubbleSizeBy')?.value || 'frequency';

    try {
        const [freqResp, gapsResp] = await Promise.all([
            fetch('/api/frequency'),
            fetch('/api/gaps')
        ]);

        const freqData = await freqResp.json();
        const gapsData = await gapsResp.json();

        const gapMap = {};
        gapsData.data.forEach(g => gapMap[g.number] = g.gap);

        const data = freqData.data.map(f => ({
            number: f.number,
            frequency: f.count,
            gap: gapMap[f.number] || 0
        }));

        renderBubble(data, sizeBy);
    } catch(err) {
        container.innerHTML = `<p class="error-text">Error: ${err.message}</p>`;
    }
}

function renderBubble(data, sizeBy) {
    const container = document.getElementById('bubbleMap');
    container.innerHTML = '';

    const width = container.clientWidth || 800;
    const height = 500;

    const svg = d3.select(container)
        .append('svg')
        .attr('width', width)
        .attr('height', height);

    const maxFreq = Math.max(...data.map(d => d.frequency));
    const maxGap = Math.max(...data.map(d => d.gap));

    const sizeScale = d3.scaleSqrt()
        .domain([0, sizeBy === 'frequency' ? maxFreq : maxGap])
        .range([8, 35]);

    const colorScale = d3.scaleSequential()
        .domain([0, maxGap])
        .interpolator(d3.interpolateRdYlGn);

    // Pack layout
    const root = d3.hierarchy({ children: data.map(d => ({ ...d, value: sizeBy === 'frequency' ? d.frequency : d.gap + 1 })) })
        .sum(d => d.value || 0);

    const pack = d3.pack()
        .size([width - 40, height - 40])
        .padding(4);

    const packed = pack(root);

    const bubbles = svg.append('g')
        .selectAll('.bubble')
        .data(packed.children)
        .enter()
        .append('g')
        .attr('class', 'bubble')
        .attr('transform', d => `translate(${d.x + 20}, ${d.y + 20})`);

    bubbles.append('circle')
        .attr('r', 0)
        .attr('fill', d => {
            if (sizeBy === 'gap') return colorScale(d.data.gap);
            const ratio = d.data.frequency / maxFreq;
            return d3.interpolateViridis(ratio);
        })
        .attr('stroke', 'rgba(255,255,255,0.2)')
        .attr('stroke-width', 1)
        .style('cursor', 'pointer')
        .transition()
        .duration(800)
        .delay((d, i) => i * 10)
        .attr('r', d => Math.min(d.r, sizeScale(sizeBy === 'frequency' ? d.data.frequency : d.data.gap)));

    bubbles.append('text')
        .attr('text-anchor', 'middle')
        .attr('dominant-baseline', 'middle')
        .attr('fill', '#fff')
        .attr('font-size', d => Math.max(8, Math.min(d.r * 0.5, 14)) + 'px')
        .attr('font-family', 'JetBrains Mono')
        .attr('font-weight', '700')
        .text(d => d.data.number)
        .style('opacity', 0)
        .transition()
        .delay(800)
        .duration(300)
        .style('opacity', d => d.r > 12 ? 1 : 0);

    // Tooltip
    const tooltip = d3.select(container)
        .append('div')
        .style('position', 'absolute')
        .style('background', 'rgba(15,15,26,0.95)')
        .style('border', '1px solid rgba(148,163,184,0.3)')
        .style('padding', '8px 12px')
        .style('border-radius', '8px')
        .style('font-size', '12px')
        .style('color', '#f1f5f9')
        .style('pointer-events', 'none')
        .style('opacity', 0);

    bubbles
        .on('mouseover', function(event, d) {
            d3.select(this).select('circle').attr('stroke', '#fbbf24').attr('stroke-width', 2);
            tooltip.transition().duration(200).style('opacity', 1);
            tooltip.html(`
                <strong>Number ${d.data.number}</strong><br>
                Frequency: ${d.data.frequency}<br>
                Gap: ${d.data.gap} draws
            `)
            .style('left', (event.offsetX + 10) + 'px')
            .style('top', (event.offsetY - 40) + 'px');
        })
        .on('mouseout', function() {
            d3.select(this).select('circle').attr('stroke', 'rgba(255,255,255,0.2)').attr('stroke-width', 1);
            tooltip.transition().duration(200).style('opacity', 0);
        })
        .on('click', (event, d) => {
            window.open(`/lookup?number=${d.data.number}`, '_blank');
        });
}
