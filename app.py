"""
Ghana Lotto Historical Analytics Dashboard
Main Flask Application
"""

import os
import json
import csv
import io
from datetime import datetime, timedelta
from flask import Flask, render_template, jsonify, request, Response, send_file
from flask_cors import CORS

from database import (
    init_db, get_db, get_draws, get_draw_count,
    get_draw_names, get_number_history, get_connection, insert_draw
)
from stats_engine import (
    frequency_count, gap_tracking, pair_cooccurrence, triplet_cooccurrence,
    day_of_week_stats, draw_type_stats, hot_cold_numbers, overdue_numbers,
    number_timeline, summary_stats, sum_analysis, odd_even_analysis,
    high_low_analysis, positional_frequency, consecutive_analysis, calendar_data,
    expected_frequency, chi_square_test, gambler_fallacy_examples,
    monte_carlo_simulation, streak_analysis, pattern_matcher,
    distribution_comparison, random_number_generator, what_if_simulator
)
from probability_engine import (
    probability_summary, number_frequency_prob, gap_probability,
    pair_probability, draw_type_analysis, recent_trends
)
from database import (
    record_prediction, get_pending_predictions, check_prediction_against_draw,
    auto_check_predictions, get_accuracy_summary
)
from auto_probability import (
    record_all_probability_picks, auto_check_all_pending,
    auto_pipeline, generate_advice
)
from ml_patterns import get_ml_summary
from scraper import (
    scrape_ghanaweb_lotto, scrape_nla_ghana, import_historical_results,
    populate_with_sample_data, cache_live_feed, fetch_page, parse_nla_results,
    fetch_all_sources
)

app = Flask(__name__)
CORS(app)

# Disclaimer constant
DISCLAIMER = (
    "Lotto draws are random and independent events. "
    "Past results do not influence future outcomes. "
    "All statistics shown are for historical reference only and do not constitute "
    "predictions or recommendations."
)


# ─── Initialize DB ───────────────────────────────────────────────────────────

with app.app_context():
    init_db()
    # Auto-populate sample data if database is empty
    if get_draw_count() == 0:
        try:
            count = populate_with_sample_data()
            print(f"[Init] Populated {count} sample draws for demo.")
        except Exception as e:
            print(f"[Init] Sample data population skipped: {e}")


# ─── Page Routes ─────────────────────────────────────────────────────────────

@app.route('/')
def index():
    """Main dashboard page."""
    return render_template('index.html', disclaimer=DISCLAIMER)


@app.route('/history')
def history_page():
    """Full history page."""
    return render_template('history.html', disclaimer=DISCLAIMER)


@app.route('/lookup')
def lookup_page():
    """Number lookup page."""
    return render_template('lookup.html', disclaimer=DISCLAIMER)


@app.route('/pairs')
def pairs_page():
    """Pairs and triplets page."""
    return render_template('pairs.html', disclaimer=DISCLAIMER)


@app.route('/advanced')
def advanced_page():
    """Advanced analysis page."""
    return render_template('advanced.html', disclaimer=DISCLAIMER)


@app.route('/probability')
def probability_page():
    """Probability analysis page."""
    return render_template('probability.html', disclaimer=DISCLAIMER)


@app.route('/visualize')
def visualize_page():
    """Advanced visualizations page."""
    return render_template('visualize.html', disclaimer=DISCLAIMER)


@app.route('/alerts')
def alerts_page():
    """Alert center page."""
    return render_template('alerts.html', disclaimer=DISCLAIMER)


@app.route('/tracker')
def tracker_page():
    """Result verification tracker page."""
    return render_template('tracker.html', disclaimer=DISCLAIMER)


@app.route('/admin')
def admin_page():
    """Admin panel for data management."""
    return render_template('admin.html', disclaimer=DISCLAIMER)


@app.route('/live')
def live_page():
    """Live feed page."""
    return render_template('live.html', disclaimer=DISCLAIMER)


# ─── API Routes ──────────────────────────────────────────────────────────────

@app.route('/api/summary')
def api_summary():
    """Get dashboard summary statistics."""
    stats = summary_stats()
    hot_cold = hot_cold_numbers()
    overdue = overdue_numbers(10)
    gaps = gap_tracking()

    # Top 10 by frequency
    freq = frequency_count()
    top_numbers = sorted(freq.items(), key=lambda x: x[1], reverse=True)[:10]

    return jsonify({
        'summary': stats,
        'hot_numbers': [{'number': n, 'count': c} for n, c in hot_cold['hot']],
        'cold_numbers': [{'number': n, 'count': c} for n, c in hot_cold['cold']],
        'overdue': [{'number': n, 'gap': g} for n, g in overdue],
        'top_frequencies': [{'number': n, 'count': c} for n, c in top_numbers],
        'disclaimer': DISCLAIMER
    })


@app.route('/api/frequency')
def api_frequency():
    """Get frequency count with optional filters."""
    start = request.args.get('start_date')
    end = request.args.get('end_date')
    draw = request.args.get('draw_name')

    freq = frequency_count(start_date=start, end_date=end, draw_name=draw)
    sorted_freq = sorted(freq.items(), key=lambda x: x[1], reverse=True)

    return jsonify({
        'data': [{'number': n, 'count': c} for n, c in sorted_freq],
        'filter': {'start_date': start, 'end_date': end, 'draw_name': draw}
    })


@app.route('/api/gaps')
def api_gaps():
    """Get gap tracking data."""
    gaps = gap_tracking()
    sorted_gaps = sorted(gaps.items(), key=lambda x: x[1], reverse=True)

    return jsonify({
        'data': [{'number': n, 'gap': g} for n, g in sorted_gaps]
    })


@app.route('/api/pairs')
def api_pairs():
    """Get pair co-occurrence stats."""
    top_n = request.args.get('top', 50, type=int)
    start = request.args.get('start_date')
    end = request.args.get('end_date')

    pairs = pair_cooccurrence(top_n=top_n, start_date=start, end_date=end)

    return jsonify({
        'data': [
            {'number1': p[0][0], 'number2': p[0][1], 'count': p[1]}
            for p in pairs
        ]
    })


@app.route('/api/triplets')
def api_triplets():
    """Get triplet co-occurrence stats."""
    top_n = request.args.get('top', 30, type=int)
    start = request.args.get('start_date')
    end = request.args.get('end_date')

    triplets = triplet_cooccurrence(top_n=top_n, start_date=start, end_date=end)

    return jsonify({
        'data': [
            {'number1': t[0][0], 'number2': t[0][1], 'number3': t[0][2], 'count': t[1]}
            for t in triplets
        ]
    })


@app.route('/api/day-of-week')
def api_day_of_week():
    """Get day-of-week statistics."""
    stats = day_of_week_stats()
    result = {}
    for day, counter in stats.items():
        result[day] = dict(counter)
    return jsonify({'data': result})


@app.route('/api/draw-types')
def api_draw_types():
    """Get draw type statistics."""
    stats = draw_type_stats()
    result = {}
    for dtype, counter in stats.items():
        result[dtype] = dict(counter)
    return jsonify({'data': result})


@app.route('/api/hot-cold')
def api_hot_cold():
    """Get hot and cold numbers."""
    period = request.args.get('period', type=int)  # days
    stats = hot_cold_numbers(period_days=period, top_n=15)

    return jsonify({
        'hot': [{'number': n, 'count': c} for n, c in stats['hot']],
        'cold': [{'number': n, 'count': c} for n, c in stats['cold']]
    })


@app.route('/api/overdue')
def api_overdue():
    """Get overdue numbers."""
    top = request.args.get('top', 15, type=int)
    overdue = overdue_numbers(top)

    return jsonify({
        'data': [{'number': n, 'gap': g} for n, g in overdue]
    })


@app.route('/api/draws')
def api_draws():
    """Get draw results with filters."""
    start = request.args.get('start_date')
    end = request.args.get('end_date')
    draw = request.args.get('draw_name')
    limit = request.args.get('limit', 100, type=int)

    draws = get_draws(start_date=start, end_date=end, draw_name=draw, limit=limit)

    return jsonify({
        'data': [dict(d) for d in draws],
        'total': len(draws)
    })


@app.route('/api/number/<int:number>')
def api_number_history(number):
    """Get history for a specific number."""
    if number < 1 or number > 90:
        return jsonify({'error': 'Number must be between 1 and 90'}), 400

    history = get_number_history(number)
    timeline = number_timeline(number, limit=100)
    freq = frequency_count()

    gaps = gap_tracking()

    return jsonify({
        'number': number,
        'total_appearances': freq.get(number, 0),
        'current_gap': gaps.get(number, 0),
        'history': [dict(h) for h in history],
        'timeline': timeline
    })


@app.route('/api/live-feed')
def api_live_feed():
    """Fetch and return latest live results."""
    all_results = []

    # Try multiple sources
    sources = [
        ('ghanaweb', scrape_ghanaweb_lotto),
        ('nla', scrape_nla_ghana),
    ]

    for source_name, scraper_fn in sources:
        try:
            results = scraper_fn()
            if results:
                cache_live_feed(source_name, results)
                all_results.extend(results)
        except Exception as e:
            print(f"[Live Feed] Error from {source_name}: {e}")

    # Also get latest from DB
    latest_draws = get_draws(limit=10)

    return jsonify({
        'live_results': all_results,
        'latest_db_draws': [dict(d) for d in latest_draws],
        'fetched_at': datetime.now().isoformat(),
        'disclaimer': DISCLAIMER
    })


@app.route('/api/refresh-live', methods=['POST'])
def api_refresh_live():
    """Manually trigger a live data refresh."""
    all_results = []

    sources = [
        ('ghanaweb', scrape_ghanaweb_lotto),
        ('nla', scrape_nla_ghana),
    ]

    imported = 0
    for source_name, scraper_fn in sources:
        try:
            results = scraper_fn()
            if results:
                cache_live_feed(source_name, results)
                imported += import_historical_results(results)
                all_results.extend(results)
        except Exception as e:
            print(f"[Live Feed] Error from {source_name}: {e}")

    return jsonify({
        'imported': imported,
        'live_results': all_results,
        'timestamp': datetime.now().isoformat()
    })


@app.route('/api/draw-names')
def api_draw_names():
    """Get list of available draw names."""
    names = get_draw_names()
    return jsonify({'data': names})


@app.route('/api/probability-summary')
def api_probability_summary():
    """Get probability analysis summary."""
    draw_type = request.args.get('draw_type')
    try:
        data = probability_summary(draw_type=draw_type)
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/frequency-prob')
def api_frequency_prob():
    """Get number frequency probability."""
    draw_type = request.args.get('draw_type')
    last_n = request.args.get('last_n', type=int)
    data = number_frequency_prob(draw_type=draw_type, last_n_draws=last_n)
    return jsonify(data)


@app.route('/api/gap-prob')
def api_gap_prob():
    """Get gap probability analysis."""
    draw_type = request.args.get('draw_type')
    data = gap_probability(draw_type=draw_type)
    return jsonify(data)


@app.route('/api/pair-prob')
def api_pair_prob():
    """Get pair co-occurrence probability."""
    draw_type = request.args.get('draw_type')
    min_count = request.args.get('min_count', 2, type=int)
    data = pair_probability(draw_type=draw_type, min_count=min_count)
    return jsonify(data)


@app.route('/api/draw-type-analysis')
def api_draw_type_analysis():
    """Get analysis by draw type."""
    data = draw_type_analysis()
    return jsonify(data)


@app.route('/api/recent-trends')
def api_recent_trends():
    """Get recent trend analysis."""
    data = recent_trends()
    return jsonify(data)


# ═══ Prediction Tracker API Routes ═══════════════════════════════════════════

@app.route('/api/prediction-stats/summary')
def api_prediction_summary():
    """Get overall prediction accuracy summary."""
    data = get_accuracy_summary()
    return jsonify(data)


@app.route('/api/prediction-stats/pending')
def api_pending_predictions():
    """Get all pending (unchecked) predictions."""
    rows = get_pending_predictions()
    return jsonify({'data': [dict(r) for r in rows]})


@app.route('/api/prediction-stats/checked')
def api_checked_predictions():
    """Get all checked predictions."""
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM prediction_records WHERE status != 'pending' ORDER BY checked_at DESC LIMIT 100"
        ).fetchall()
    return jsonify({'data': [dict(r) for r in rows]})


@app.route('/api/prediction-stats/method-stats')
def api_method_stats():
    """Get accuracy stats by method."""
    with get_db() as conn:
        rows = conn.execute("""
            SELECT method, 
                   COUNT(*) as total,
                   SUM(CASE WHEN status = 'hit' THEN 1 ELSE 0 END) as hits,
                   SUM(CASE WHEN status = 'partial' THEN 1 ELSE 0 END) as partial,
                   SUM(CASE WHEN status = 'miss' THEN 1 ELSE 0 END) as misses,
                   ROUND(AVG(matches), 2) as avg_matches
            FROM prediction_records
            WHERE status != 'pending'
            GROUP BY method
            ORDER BY total DESC
        """).fetchall()
    return jsonify({'data': [dict(r) for r in rows]})


@app.route('/api/prediction-stats/record', methods=['POST'])
def api_record_prediction():
    """Record a new prediction before a draw."""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    required = ['draw_date', 'draw_name', 'method', 'predicted_numbers']
    for field in required:
        if field not in data:
            return jsonify({'error': f'Missing field: {field}'}), 400
    
    numbers = data['predicted_numbers']
    if not isinstance(numbers, list) or len(numbers) != 5:
        return jsonify({'error': 'Need exactly 5 numbers'}), 400
    
    for n in numbers:
        if not isinstance(n, int) or n < 1 or n > 90:
            return jsonify({'error': f'Invalid number: {n}'}), 400
    
    if len(set(numbers)) != 5:
        return jsonify({'error': 'All numbers must be unique'}), 400
    
    pred_id = record_prediction(
        data['draw_date'],
        data['draw_name'],
        data['method'],
        numbers
    )
    
    return jsonify({'success': True, 'id': pred_id})


@app.route('/api/prediction-stats/check', methods=['POST'])
def api_check_prediction():
    """Check a prediction against an actual draw result."""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    pred_id = data.get('prediction_id')
    actual_numbers = data.get('actual_numbers')
    
    if not pred_id or not actual_numbers:
        return jsonify({'error': 'Need prediction_id and actual_numbers'}), 400
    
    # Parse actual numbers
    try:
        nums = [int(n.strip()) for n in actual_numbers.split(',') if n.strip().isdigit()]
        if len(nums) != 5:
            return jsonify({'error': 'Need exactly 5 actual numbers'}), 400
    except Exception:
        return jsonify({'error': 'Invalid number format'}), 400
    
    actual_str = ','.join(str(n) for n in sorted(nums))
    result = check_prediction_against_draw(pred_id, actual_str)
    
    if result:
        return jsonify({'success': True, 'result': result})
    else:
        return jsonify({'error': 'Prediction not found'}), 404


@app.route('/api/prediction-stats/auto-check', methods=['POST'])
def api_auto_check():
    """Auto-check all pending predictions for a specific draw."""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    draw_date = data.get('draw_date')
    actual_numbers = data.get('actual_numbers')
    
    if not draw_date or not actual_numbers:
        return jsonify({'error': 'Need draw_date and actual_numbers'}), 400
    
    try:
        nums = [int(n.strip()) for n in actual_numbers.split(',') if n.strip().isdigit()]
        if len(nums) != 5:
            return jsonify({'error': 'Need exactly 5 numbers'}), 400
    except Exception:
        return jsonify({'error': 'Invalid number format'}), 400
    
    actual_str = ','.join(str(n) for n in sorted(nums))
    results = auto_check_predictions(draw_date, actual_str)
    
    return jsonify({
        'success': True,
        'checked': len(results),
        'results': results
    })


# ═══ LIVE FEED & AUTO-SYNC API ═══════════════════════════════════════════════

@app.route('/api/live-feed/latest')
def api_latest_draw():
    """Get the single most recent draw."""
    draws = get_draws(limit=1)
    if draws:
        return jsonify({'draw': dict(draws[0])})
    return jsonify({'draw': None})


@app.route('/api/live-feed/full-sync')
def api_full_sync():
    """
    Full synchronization endpoint.
    Returns all draws in optimized format for client-side sync.
    """
    draws = get_draws(limit=500)  # Last 500 draws
    return jsonify({
        'draws': [dict(d) for d in draws],
        'total': len(draws),
        'synced_at': datetime.now().isoformat(),
        'status': 'ok'
    })


@app.route('/api/live-feed/trigger-fetch', methods=['POST'])
def api_trigger_fetch():
    """Trigger immediate fetch from 590mobile.com.gh + auto-record probability picks."""
    try:
        from scraper import fetch_590mobile, import_historical_results
        results = fetch_590mobile(max_pages=3)  # Fetch last ~180 draws
        imported = import_historical_results(results)
        
        # Auto-generate probability picks for the most recent draw
        auto_picks = []
        if results:
            latest = results[0]
            auto_picks = record_all_probability_picks(latest['date'], latest['name'])
        
        return jsonify({
            'success': True,
            'fetched': len(results),
            'imported': imported,
            'auto_picks_recorded': len(auto_picks),
            'latest_draw': results[0] if results else None,
            'message': f'Fetched {len(results)}, imported {imported}, recorded {len(auto_picks)} probability picks'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/live-feed/health')
def api_live_health():
    """Health check for live sync."""
    draws = get_draws(limit=1)
    if draws:
        return jsonify({
            'status': 'ok',
            'latest_draw': dict(draws[0]),
            'timestamp': datetime.now().isoformat()
        })
    return jsonify({'status': 'no_data', 'timestamp': datetime.now().isoformat()})


# ═══ AUTO PROBABILITY CHECKING API ═════════════════════════════════════════

@app.route('/api/auto-prob/record', methods=['POST'])
def api_auto_record_picks():
    """
    Auto-generate and record probability picks for a specific draw.
    Expects: {draw_date, draw_name}
    """
    data = request.get_json()
    if not data or 'draw_date' not in data or 'draw_name' not in data:
        return jsonify({'error': 'Need draw_date and draw_name'}), 400
    
    recorded = record_all_probability_picks(data['draw_date'], data['draw_name'])
    
    return jsonify({
        'success': True,
        'recorded': len(recorded),
        'picks': recorded
    })


@app.route('/api/auto-prob/check', methods=['POST'])
def api_auto_check_picks():
    """
    Auto-check all pending picks against an actual draw.
    Expects: {draw_date, actual_numbers}
    """
    data = request.get_json()
    if not data or 'draw_date' not in data or 'actual_numbers' not in data:
        return jsonify({'error': 'Need draw_date and actual_numbers'}), 400
    
    checked = auto_check_all_pending(data['draw_date'], data['actual_numbers'])
    
    return jsonify({
        'success': True,
        'checked': len(checked),
        'results': checked
    })


@app.route('/api/auto-prob/pipeline', methods=['POST'])
def api_auto_pipeline():
    """
    Full pipeline: record picks + check if actual numbers provided.
    Expects: {draw_date, draw_name, actual_numbers (optional)}
    """
    data = request.get_json()
    if not data or 'draw_date' not in data or 'draw_name' not in data:
        return jsonify({'error': 'Need draw_date and draw_name'}), 400
    
    actual = data.get('actual_numbers')
    summary = auto_pipeline(data['draw_date'], data['draw_name'], actual)
    
    return jsonify({
        'success': True,
        'summary': summary
    })


@app.route('/api/auto-prob/advice')
def api_auto_advice():
    """Get accuracy analysis and advice on which methods work best."""
    advice = generate_advice()
    return jsonify(advice)


@app.route('/auto-prob-dashboard')
def auto_prob_dashboard_page():
    """Probability vs Actual dashboard page."""
    return render_template('auto_prob_dashboard.html', disclaimer=DISCLAIMER)


@app.route('/api/ml-patterns')
def api_ml_patterns():
    """Get ML pattern detection results."""
    data = get_ml_summary()
    return jsonify(data)


@app.route('/ml-patterns')
def ml_patterns_page():
    """ML Patterns dashboard page."""
    return render_template('ml_patterns.html', disclaimer=DISCLAIMER)


@app.route('/api/fetch-live', methods=['POST'])
def api_fetch_live():
    """Fetch live results from all sources and import them."""
    try:
        results = fetch_all_sources()
        
        if not results:
            return jsonify({
                'success': False,
                'message': 'No results found from any source. The websites may have changed their structure.'
            })
        
        imported = 0
        with get_db() as conn:
            for result in results:
                try:
                    draw_id = insert_draw(
                        conn,
                        result['date'],
                        result.get('time', ''),
                        result.get('name', 'General'),
                        result['numbers'],
                        result.get('bonus'),
                        result.get('source', 'Live')
                    )
                    if draw_id:
                        imported += 1
                except Exception as e:
                    pass  # Skip duplicates
        
        return jsonify({
            'success': True,
            'imported': imported,
            'total_found': len(results),
            'message': f'Found {len(results)} results, imported {imported} new draws.'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        })


@app.route('/api/clear-data', methods=['POST'])
def api_clear_data():
    """Clear all sample/demo data from the database."""
    try:
        with get_db() as conn:
            conn.execute("DELETE FROM draw_numbers")
            conn.execute("DELETE FROM draws")
            conn.execute("DELETE FROM live_feed")
        
        return jsonify({
            'success': True,
            'message': 'All data cleared successfully.'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        })


@app.route('/api/bulk-upload', methods=['POST'])
def api_bulk_upload():
    """Bulk upload draws from pasted text/CSV data."""
    payload = request.get_json()
    data = payload.get('data', '')
    
    if not data:
        return jsonify({'success': False, 'message': 'No data provided'})
    
    lines = data.strip().split('\n')
    imported = 0
    errors = []
    
    with get_db() as conn:
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            if not line:
                continue
            
            parts = [p.strip() for p in line.split(',')]
            
            if len(parts) < 6:
                errors.append(f"Line {line_num}: Not enough fields")
                continue
            
            try:
                date_str = parts[0]
                draw_name = parts[1]
                numbers = [int(p) for p in parts[2:7] if p.isdigit()]
                bonus = int(parts[7]) if len(parts) > 7 and parts[7].isdigit() else None
                
                if len(numbers) != 5:
                    errors.append(f"Line {line_num}: Need exactly 5 numbers")
                    continue
                
                if any(n < 1 or n > 90 for n in numbers):
                    errors.append(f"Line {line_num}: Numbers must be 1-90")
                    continue
                
                draw_id = insert_draw(conn, date_str, '16:00', draw_name, numbers, bonus)
                if draw_id:
                    imported += 1
                else:
                    errors.append(f"Line {line_num}: Duplicate")
                    
            except Exception as e:
                errors.append(f"Line {line_num}: {str(e)}")
    
    return jsonify({
        'success': True,
        'imported': imported,
        'errors': errors
    })


@app.route('/api/upload-screenshots', methods=['POST'])
def api_upload_screenshots():
    """Upload screenshots for manual review."""
    files = request.files.getlist('screenshots')
    
    if not files:
        return jsonify({'success': False, 'message': 'No files uploaded'})
    
    uploaded = []
    upload_dir = os.path.join(os.path.dirname(__file__), 'data', 'screenshots')
    os.makedirs(upload_dir, exist_ok=True)
    
    for file in files:
        if file and file.filename:
            filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
            filepath = os.path.join(upload_dir, filename)
            file.save(filepath)
            uploaded.append(filename)
    
    return jsonify({
        'success': True,
        'count': len(uploaded),
        'files': uploaded
    })


@app.route('/api/screenshots')
def api_screenshots():
    """List uploaded screenshots."""
    upload_dir = os.path.join(os.path.dirname(__file__), 'data', 'screenshots')
    
    if not os.path.exists(upload_dir):
        return jsonify({'screenshots': []})
    
    screenshots = []
    for filename in sorted(os.listdir(upload_dir), reverse=True):
        if filename.endswith(('.png', '.jpg', '.jpeg', '.gif')):
            screenshots.append({
                'filename': filename,
                'url': f'/data/screenshots/{filename}',
                'date': datetime.fromtimestamp(
                    os.path.getctime(os.path.join(upload_dir, filename))
                ).strftime('%Y-%m-%d %H:%M')
            })
    
    return jsonify({'screenshots': screenshots})


@app.route('/data/screenshots/<filename>')
def serve_screenshot(filename):
    """Serve uploaded screenshot files."""
    upload_dir = os.path.join(os.path.dirname(__file__), 'data', 'screenshots')
    return send_file(os.path.join(upload_dir, filename))


@app.route('/api/sum-analysis')
def api_sum_analysis():
    """Get sum analysis statistics."""
    start = request.args.get('start_date')
    end = request.args.get('end_date')
    data = sum_analysis(start_date=start, end_date=end)
    return jsonify(data)


@app.route('/api/odd-even')
def api_odd_even():
    """Get odd/even ratio analysis."""
    start = request.args.get('start_date')
    end = request.args.get('end_date')
    data = odd_even_analysis(start_date=start, end_date=end)
    return jsonify(data)


@app.route('/api/high-low')
def api_high_low():
    """Get high/low split analysis."""
    start = request.args.get('start_date')
    end = request.args.get('end_date')
    data = high_low_analysis(start_date=start, end_date=end)
    return jsonify(data)


@app.route('/api/positional')
def api_positional():
    """Get positional frequency analysis."""
    start = request.args.get('start_date')
    end = request.args.get('end_date')
    data = positional_frequency(start_date=start, end_date=end)
    return jsonify(data)


@app.route('/api/consecutive')
def api_consecutive():
    """Get consecutive number analysis."""
    start = request.args.get('start_date')
    end = request.args.get('end_date')
    data = consecutive_analysis(start_date=start, end_date=end)
    return jsonify(data)


@app.route('/api/calendar')
def api_calendar():
    """Get calendar heatmap data."""
    year = request.args.get('year', type=int)
    data = calendar_data(year=year)
    return jsonify(data)


@app.route('/api/manual-entry', methods=['POST'])
def api_manual_entry():
    """Manually add a draw result."""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    required = ['draw_date', 'numbers']
    for field in required:
        if field not in data:
            return jsonify({'error': f'Missing required field: {field}'}), 400
    
    numbers = data['numbers']
    if not isinstance(numbers, list) or len(numbers) != 5:
        return jsonify({'error': 'Numbers must be a list of exactly 5 integers'}), 400
    
    for n in numbers:
        if not isinstance(n, int) or n < 1 or n > 90:
            return jsonify({'error': f'Invalid number: {n}. Must be integer 1-90'}), 400
    
    if len(set(numbers)) != 5:
        return jsonify({'error': 'All 5 numbers must be unique'}), 400
    
    try:
        with get_db() as conn:
            draw_id = insert_draw(
                conn,
                data['draw_date'],
                data.get('draw_time', ''),
                data.get('draw_name', 'Manual Entry'),
                numbers,
                data.get('bonus_number'),
                data.get('draw_machine', 'Manual')
            )
        
        if draw_id:
            return jsonify({'success': True, 'draw_id': draw_id, 'message': 'Draw added successfully'})
        else:
            return jsonify({'error': 'Duplicate draw already exists'}), 409
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/bulk-import', methods=['POST'])
def api_bulk_import():
    """Bulk import draws from JSON array."""
    data = request.get_json()
    
    if not data or 'draws' not in data:
        return jsonify({'error': 'No draws data provided'}), 400
    
    draws = data['draws']
    if not isinstance(draws, list):
        return jsonify({'error': 'Draws must be an array'}), 400
    
    imported = 0
    errors = []
    
    with get_db() as conn:
        for idx, draw in enumerate(draws):
            try:
                numbers = draw.get('numbers', [])
                if not isinstance(numbers, list) or len(numbers) != 5:
                    errors.append(f'Row {idx+1}: Must have exactly 5 numbers')
                    continue
                
                valid = True
                for n in numbers:
                    if not isinstance(n, int) or n < 1 or n > 90:
                        errors.append(f'Row {idx+1}: Invalid number {n}')
                        valid = False
                        break
                
                if not valid:
                    continue
                
                draw_id = insert_draw(
                    conn,
                    draw['draw_date'],
                    draw.get('draw_time', ''),
                    draw.get('draw_name', 'Bulk Import'),
                    numbers,
                    draw.get('bonus_number'),
                    draw.get('draw_machine', 'Bulk Import')
                )
                if draw_id:
                    imported += 1
            except Exception as e:
                errors.append(f'Row {idx+1}: {str(e)}')
    
    return jsonify({
        'imported': imported,
        'errors': errors,
        'total': len(draws)
    })


# ─── Probability Education API Routes ────────────────────────────────────────

@app.route('/api/expected-frequency')
def api_expected_frequency():
    """Get expected frequency calculations."""
    draw_count = get_draw_count()
    data = expected_frequency(total_draws=draw_count)
    data['actual_draws'] = draw_count
    return jsonify(data)


@app.route('/api/chi-square')
def api_chi_square():
    """Run chi-square randomness test."""
    data = chi_square_test()
    return jsonify(data)


@app.route('/api/gambler-fallacy')
def api_gambler_fallacy():
    """Get gambler's fallacy simulation examples."""
    data = gambler_fallacy_examples()
    return jsonify(data)


@app.route('/api/monte-carlo')
def api_monte_carlo():
    """Run Monte Carlo simulation."""
    sims = request.args.get('simulations', 10000, type=int)
    sims = min(sims, 100000)  # Cap at 100k
    data = monte_carlo_simulation(num_simulations=sims)
    return jsonify(data)


@app.route('/api/streaks')
def api_streaks():
    """Get streak analysis."""
    data = streak_analysis()
    return jsonify(data)


@app.route('/api/pattern-match', methods=['POST'])
def api_pattern_match():
    """Find historical draws matching a pattern."""
    payload = request.get_json()
    if not payload or 'numbers' not in payload:
        return jsonify({'error': 'Provide numbers array'}), 400
    
    numbers = payload['numbers']
    if not isinstance(numbers, list):
        return jsonify({'error': 'numbers must be an array'}), 400
    
    # Validate
    for n in numbers:
        if not isinstance(n, int) or n < 1 or n > 90:
            return jsonify({'error': f'Invalid number: {n}'}), 400
    
    data = pattern_matcher(numbers)
    return jsonify(data)


@app.route('/api/distribution-comparison')
def api_distribution_comparison():
    """Compare actual vs expected distribution."""
    data = distribution_comparison()
    return jsonify(data)


@app.route('/api/random-numbers')
def api_random_numbers():
    """Generate random numbers."""
    count = request.args.get('count', 5, type=int)
    count = min(max(count, 1), 10)
    data = random_number_generator(count=count)
    return jsonify(data)


@app.route('/api/what-if', methods=['POST'])
def api_what_if():
    """What-if simulator for historical performance."""
    payload = request.get_json()
    if not payload or 'numbers' not in payload:
        return jsonify({'error': 'Provide numbers array'}), 400
    
    numbers = payload['numbers']
    if not isinstance(numbers, list) or len(numbers) == 0:
        return jsonify({'error': 'numbers must be a non-empty array'}), 400
    
    for n in numbers:
        if not isinstance(n, int) or n < 1 or n > 90:
            return jsonify({'error': f'Invalid number: {n}'}), 400
    
    start = payload.get('start_date')
    end = payload.get('end_date')
    data = what_if_simulator(numbers, start_date=start, end_date=end)
    return jsonify(data)


# ─── Export Routes ───────────────────────────────────────────────────────────

@app.route('/export/frequency')
def export_frequency_csv():
    """Export frequency data as CSV."""
    start = request.args.get('start_date')
    end = request.args.get('end_date')
    draw = request.args.get('draw_name')

    freq = frequency_count(start_date=start, end_date=end, draw_name=draw)
    sorted_freq = sorted(freq.items(), key=lambda x: x[1], reverse=True)

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Number', 'Frequency', 'Percentage'])

    total = sum(f for _, f in sorted_freq)
    for num, count in sorted_freq:
        pct = round(count / total * 100, 2) if total > 0 else 0
        writer.writerow([num, count, pct])

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'frequency_analysis.csv'}
    )


@app.route('/export/draws')
def export_draws_csv():
    """Export draw results as CSV."""
    start = request.args.get('start_date')
    end = request.args.get('end_date')
    draw = request.args.get('draw_name')
    limit = request.args.get('limit', 10000, type=int)

    draws = get_draws(start_date=start, end_date=end, draw_name=draw, limit=limit)

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Date', 'Time', 'Draw Name', 'Numbers', 'Bonus', 'Machine'])

    for d in draws:
        writer.writerow([d['draw_date'], d['draw_time'], d['draw_name'],
                         d['numbers'], d['bonus_number'], d['draw_machine']])

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'ghana_lotto_draws.csv'}
    )


@app.route('/export/gaps')
def export_gaps_csv():
    """Export gap data as CSV."""
    gaps = gap_tracking()
    sorted_gaps = sorted(gaps.items(), key=lambda x: x[1], reverse=True)

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Number', 'Draws Since Last Appearance'])

    for num, gap in sorted_gaps:
        writer.writerow([num, gap])

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'number_gaps.csv'}
    )


@app.route('/export/pairs')
def export_pairs_csv():
    """Export pair co-occurrence data as CSV."""
    pairs = pair_cooccurrence(top_n=100)

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Number 1', 'Number 2', 'Co-occurrences'])

    for pair, count in pairs:
        writer.writerow([pair[0], pair[1], count])

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'pair_cooccurrences.csv'}
    )


@app.route('/export/number/<int:number>')
def export_number_history_csv(number):
    """Export a specific number's history as CSV."""
    if number < 1 or number > 90:
        return jsonify({'error': 'Invalid number'}), 400

    history = get_number_history(number)

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Date', 'Time', 'Draw Name', 'Numbers'])

    for h in history:
        writer.writerow([h['draw_date'], h['draw_time'], h['draw_name'], h['numbers']])

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': f'number_{number}_history.csv'}
    )


@app.route('/export/report')
def export_full_report():
    """Generate a full PDF report."""
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.units import inch

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        styles = getSampleStyleSheet()
        elements = []

        # Title
        title = Paragraph("Ghana Lotto Historical Analytics Report", styles['Title'])
        elements.append(title)
        elements.append(Spacer(1, 0.2 * inch))

        # Disclaimer
        disc = Paragraph(
            "<i>" + DISCLAIMER + "</i>",
            styles['Normal']
        )
        elements.append(disc)
        elements.append(Spacer(1, 0.3 * inch))

        # Date
        date_p = Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal'])
        elements.append(date_p)
        elements.append(Spacer(1, 0.2 * inch))

        # Summary
        stats = summary_stats()
        elements.append(Paragraph("Summary", styles['Heading2']))
        summary_data = [
            ['Total Draws', str(stats['total_draws'])],
            ['Date Range', f"{stats['earliest_date']} to {stats['latest_date']}"],
            ['Unique Numbers Drawn', str(stats['unique_numbers'])],
        ]
        t = Table(summary_data, colWidths=[3*inch, 3*inch])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#1a1a2e')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        elements.append(t)
        elements.append(Spacer(1, 0.3 * inch))

        # Top frequencies
        freq = frequency_count()
        top_freq = sorted(freq.items(), key=lambda x: x[1], reverse=True)[:20]
        elements.append(Paragraph("Top 20 Most Frequent Numbers", styles['Heading2']))

        freq_data = [['Number', 'Frequency']]
        for num, count in top_freq:
            freq_data.append([str(num), str(count)])

        t2 = Table(freq_data, colWidths=[1.5*inch, 1.5*inch])
        t2.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#16213e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        elements.append(t2)
        elements.append(Spacer(1, 0.3 * inch))

        # Overdue numbers
        overdue = overdue_numbers(15)
        elements.append(Paragraph("Most Overdue Numbers", styles['Heading2']))

        overdue_data = [['Number', 'Draws Since Last Appearance']]
        for num, gap in overdue:
            overdue_data.append([str(num), str(gap)])

        t3 = Table(overdue_data, colWidths=[2*inch, 2.5*inch])
        t3.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0f3460')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        elements.append(t3)

        doc.build(elements)
        buffer.seek(0)

        return send_file(
            buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name='ghana_lotto_report.pdf'
        )
    except ImportError:
        return jsonify({'error': 'PDF generation not available'}), 500


# ─── Run ─────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
