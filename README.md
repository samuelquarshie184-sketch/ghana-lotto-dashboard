# 🎱 Ghana Lotto Historical Analytics Dashboard

A professional, cinematic-grade web dashboard for tracking and analyzing historical Ghanaian lottery results (5/90 system, NLA-style draws).

## ⚠️ Important Disclaimer

**This dashboard is for historical and statistical analysis only.** Lotto draws are random and independent events. Past results do not influence future outcomes. This system **never claims to predict or forecast** future draw results. No "sure numbers," "bankers," or confidence-implying labels are used anywhere.

---

## 🎯 Features

### 1. Advanced Statistical Analysis
- **Sum Analysis** — Average sum per draw, min/max range, distribution histogram
- **Odd/Even Ratios** — Distribution of odd vs even combinations per draw
- **High/Low Splits** — Patterns for low (1-45) vs high (46-90) numbers
- **Consecutive Number Analysis** — How often consecutive pairs appear
- **Positional Frequency** — Most common numbers in each sorted position (1st–5th)
- **Calendar Heatmap** — GitHub-style graph showing draw frequency by date

### 2. Manual Data Entry
- Web form to manually add draws with full validation
- Duplicate detection and number range enforcement
- Bulk import via JSON API
- Supports all draw types (Monday Special, Mid Week, etc.)

### 3. Progressive Web App (PWA)
- Install on phone/tablet as a native-feeling app
- Offline support with cached dashboard
- Service worker for fast repeat visits
- Install prompt for easy setup

### 4. Data Ingestion & Live Feed
- Scrape/import from public NLA result sources
- Live feed with auto-refresh capability
- Sample data generator (500+ draws)
- Multiple parsing strategies as fallbacks

### 5. Statistics Engine
- Frequency analysis (all 90 numbers)
- Gap tracking (draws since last appearance)
- Pair/Triplet co-occurrence analysis
- Day-of-week and draw type breakdowns
- Hot/Cold numbers with selectable time windows
- Overdue numbers tracking

### 6. Cinematic Dashboard UI
- Dark theme with gradient accents and animations
- Animated number reveals and ball effects
- Interactive heatmap (90-cell grid)
- Smooth Chart.js visualizations
- Results ticker with latest draws
- Fully responsive design

### 7. Search & Filter
- Look up any number's full history (1–90)
- Filter by date range, draw type, or preset period
- Quick-pick buttons for common numbers

### 8. Export
- CSV exports for all analysis types
- Full PDF reports with summary tables
- Individual number history export

### 9. 🧪 Probability Education Lab (NEW!)
Honest, interactive tools to understand randomness and probability:
1. **Expected Frequency Calculator** — What randomness mathematically looks like
2. **Chi-Square Randomness Test** — Statistical test for uniform distribution
3. **Gambler's Fallacy Explainer** — Interactive simulation showing why "due" numbers aren't actually due
4. **Monte Carlo Simulator** — Generate up to 100,000 random draws to see expected variation
5. **Historical Pattern Viewer** — Find draws matching specific number combinations
6. **Streak Analyzer** — Active and historical streaks (factual, not predictive)
7. **Distribution Visualizer** — Compare actual data to theoretical uniform distribution
8. **Random Number Generator** — Clearly labeled as random, not predictive
9. **What-If Simulator** — "If you played these numbers historically, here's what would have happened"
10. **Key Takeaways** — Educational summary of probability principles

---

## 🚀 Quick Start

```bash
cd ghana-lotto-dashboard
pip install -r requirements.txt
bash start.sh
# Opens at http://localhost:5000
```

---

## 📁 Project Structure

```
ghana-lotto-dashboard/
├── app.py                  # Flask application & API routes
├── database.py             # Database schema & queries
├── stats_engine.py         # Statistical computations (12 analysis functions)
├── scraper.py              # Web scraping & data import
├── requirements.txt        # Python dependencies
├── start.sh               # One-command startup
├── data/
│   └── ghana_lotto.db     # SQLite database
├── static/
│   ├── css/style.css      # Cinematic dark theme
│   ├── js/app.js          # Dashboard interactions
│   ├── manifest.json      # PWA manifest
│   ├── sw.js              # Service worker
│   └── icons/             # PWA icons (192px, 512px)
└── templates/
    ├── index.html          # Main dashboard
    ├── advanced.html       # Advanced analysis (NEW)
    ├── history.html        # Results history
    ├── lookup.html         # Number lookup
    ├── pairs.html          # Pairs & triplets
    └── live.html           # Live feed + manual entry
```

---

## 🔌 API Endpoints

### Statistics
| Endpoint | Description |
|----------|-------------|
| `GET /api/summary` | Dashboard summary |
| `GET /api/frequency` | Number frequency counts |
| `GET /api/gaps` | Gap tracking |
| `GET /api/pairs` | Pair co-occurrence |
| `GET /api/triplets` | Triplet co-occurrence |
| `GET /api/hot-cold` | Hot & cold numbers |
| `GET /api/overdue` | Overdue numbers |
| `GET /api/sum-analysis` | Sum distribution (NEW) |
| `GET /api/odd-even` | Odd/even ratios (NEW) |
| `GET /api/high-low` | High/low splits (NEW) |
| `GET /api/positional` | Positional frequency (NEW) |
| `GET /api/consecutive` | Consecutive analysis (NEW) |
| `GET /api/calendar` | Calendar heatmap data (NEW) |

### Data Management
| Endpoint | Description |
|----------|-------------|
| `GET /api/draws` | Draw results |
| `GET /api/number/<n>` | Number history |
| `GET /api/live-feed` | Latest live results |
| `POST /api/refresh-live` | Trigger live refresh |
| `POST /api/manual-entry` | Add single draw (NEW) |
| `POST /api/bulk-import` | Bulk import draws (NEW) |

### Exports
| Endpoint | Description |
|----------|-------------|
| `GET /export/frequency` | Frequency CSV |
| `GET /export/draws` | Draws CSV |
| `GET /export/gaps` | Gaps CSV |
| `GET /export/pairs` | Pairs CSV |
| `GET /export/number/<n>` | Number history CSV |
| `GET /export/report` | Full PDF report |

---

## 📱 PWA Installation

1. Open the dashboard in Chrome/Edge on mobile or desktop
2. Look for the "Install App" prompt or use browser's "Add to Home Screen"
3. The app will work offline with cached data

---

## ✏️ Manual Entry API

### Add Single Draw
```bash
POST /api/manual-entry
Content-Type: application/json

{
    "draw_date": "2024-01-15",
    "draw_time": "16:00",
    "draw_name": "National Weekly",
    "numbers": [5, 12, 34, 56, 78],
    "bonus_number": 23
}
```

### Bulk Import
```bash
POST /api/bulk-import
Content-Type: application/json

{
    "draws": [
        {"draw_date": "2024-01-15", "numbers": [5, 12, 34, 56, 78]},
        {"draw_date": "2024-01-16", "numbers": [3, 19, 44, 61, 82]}
    ]
}
```

---

## ⚖️ Legal Notice

This dashboard is for **educational and personal reference purposes only**. It does not provide gambling advice, predictions, or forecasts. Lottery draws are random events, and no statistical analysis can predict future outcomes.
