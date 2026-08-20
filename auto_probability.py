"""
Auto Probability Engine
Generates picks from each method, auto-records them,
and auto-checks against actual draws.
"""

from probability_engine import (
    number_frequency_prob, gap_probability, pair_probability, recent_trends
)
from database import record_prediction, get_pending_predictions, check_prediction_against_draw, get_db
from datetime import datetime, timedelta


# ═══ Pick Generation Methods ═══════════════════════════════════════════════

def generate_hot_numbers_pick(n=5):
    """Pick the n most frequent numbers."""
    data = number_frequency_prob()
    return [item['number'] for item in data['hot_numbers'][:n]]


def generate_cold_numbers_pick(n=5):
    """Pick the n least frequent numbers."""
    data = number_frequency_prob()
    return [item['number'] for item in data['cold_numbers'][:n]]


def generate_overdue_pick(n=5):
    """Pick the n most overdue numbers."""
    data = gap_probability()
    return [item['number'] for item in data['most_overdue'][:n]]


def generate_top_pairs_pick():
    """Pick numbers from the top co-occurring pair."""
    data = pair_probability()
    if data['pairs']:
        top = data['pairs'][0]
        return [top['number1'], top['number2']]
    return []


def generate_trending_up_pick(n=5):
    """Pick numbers trending up in last 30 draws."""
    data = recent_trends()
    if 'last_30' in data:
        return [item['number'] for item in data['last_30']['top_trending_up'][:n]]
    return []


def generate_mixed_pick(n=5):
    """Mix: 1 hot, 1 overdue, 1 trending, 2 from top pairs."""
    picks = set()
    
    hot = generate_hot_numbers_pick(2)
    picks.update(hot[:1])
    
    overdue = generate_overdue_pick(2)
    picks.update(overdue[:1])
    
    trending = generate_trending_up_pick(2)
    picks.update(trending[:1])
    
    pairs = generate_top_pairs_pick()
    picks.update(pairs[:2])
    
    # Fill remaining with hot numbers
    while len(picks) < n:
        more_hot = generate_hot_numbers_pick(n + len(picks))
        for num in more_hot:
            if num not in picks:
                picks.add(num)
                if len(picks) >= n:
                    break
    
    return sorted(list(picks))[:n]


# ═══ Auto Record All Methods ═══════════════════════════════════════════════

METHODS = {
    'hot_numbers': generate_hot_numbers_pick,
    'cold_numbers': generate_cold_numbers_pick,
    'overdue': generate_overdue_pick,
    'trending_up': generate_trending_up_pick,
    'mixed': generate_mixed_pick,
}

def record_all_probability_picks(draw_date, draw_name):
    """
    Generate and record picks from ALL methods for a given draw.
    Returns list of recorded prediction IDs.
    """
    recorded = []
    
    for method_name, generator in METHODS.items():
        try:
            numbers = generator()
            if numbers and len(numbers) == 5 and all(1 <= n <= 90 for n in numbers):
                pred_id = record_prediction(draw_date, draw_name, method_name, numbers)
                recorded.append({
                    'id': pred_id,
                    'method': method_name,
                    'numbers': numbers
                })
        except Exception as e:
            print(f"[AutoProb] Error recording {method_name}: {e}")
    
    return recorded


# ═══ Auto Check Against Actual Draw ════════════════════════════════════════

def auto_check_all_pending(draw_date, actual_numbers_str):
    """
    Check all pending predictions for a given draw date against actual numbers.
    Returns list of results with accuracy info.
    """
    pending = get_pending_predictions()
    results = []
    
    for pred in pending:
        if pred['draw_date'] == draw_date:
            result = check_prediction_against_draw(pred['id'], actual_numbers_str)
            if result:
                results.append(result)
    
    return results


# ═══ Full Auto Pipeline ════════════════════════════════════════════════════

def auto_pipeline(draw_date, draw_name, actual_numbers_str=None):
    """
    Complete auto pipeline:
    1. Generate picks from all methods
    2. Record them
    3. If actual numbers provided, check them
    Returns summary.
    """
    summary = {
        'draw_date': draw_date,
        'draw_name': draw_name,
        'recorded': [],
        'checked': [],
        'accuracy_by_method': {}
    }
    
    # Step 1: Record picks
    recorded = record_all_probability_picks(draw_date, draw_name)
    summary['recorded'] = recorded
    
    # Step 2: Check if actual numbers provided
    if actual_numbers_str:
        checked = auto_check_all_pending(draw_date, actual_numbers_str)
        summary['checked'] = checked
        
        # Calculate accuracy by method
        for result in checked:
            method = result['method']
            if method not in summary['accuracy_by_method']:
                summary['accuracy_by_method'][method] = {
                    'total': 0, 'hits': 0, 'partial': 0, 'misses': 0, 'total_matches': 0
                }
            stats = summary['accuracy_by_method'][method]
            stats['total'] += 1
            stats['total_matches'] += result['matches']
            if result['status'] == 'hit':
                stats['hits'] += 1
            elif result['status'] == 'partial':
                stats['partial'] += 1
            else:
                stats['misses'] += 1
    
    return summary


# ═══ Advice Generator ══════════════════════════════════════════════════════

def generate_advice():
    """
    Analyze historical accuracy and generate advice on which methods work best.
    """
    with get_db() as conn:
        rows = conn.execute("""
            SELECT method, 
                   COUNT(*) as total,
                   SUM(CASE WHEN status = 'hit' THEN 1 ELSE 0 END) as hits,
                   SUM(CASE WHEN status = 'partial' THEN 1 ELSE 0 END) as partial,
                   SUM(CASE WHEN status = 'miss' THEN 1 ELSE 0 END) as misses,
                   ROUND(AVG(matches), 2) as avg_matches,
                   ROUND(SUM(CASE WHEN status = 'hit' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) as hit_rate
            FROM prediction_records
            WHERE status != 'pending'
            GROUP BY method
            ORDER BY hit_rate DESC
        """).fetchall()
    
    if not rows:
        return {
            'message': 'Not enough data yet. Record some picks and check them against actual draws.',
            'methods': [],
            'best_method': None,
            'worst_method': None
        }
    
    methods = []
    for r in rows:
        d = dict(r)
        # Generate advice per method
        if d['hit_rate'] >= 40:
            d['advice'] = ' Strong performance. Consider using this method.'
            d['rating'] = 'excellent'
        elif d['hit_rate'] >= 25:
            d['advice'] = '✅ Decent performance. Worth trying.'
            d['rating'] = 'good'
        elif d['hit_rate'] >= 15:
            d['advice'] = '⚠️ Moderate performance. Use with caution.'
            d['rating'] = 'moderate'
        else:
            d['advice'] = '❌ Low hit rate. Not recommended as primary method.'
            d['rating'] = 'poor'
        methods.append(d)
    
    best = methods[0] if methods else None
    worst = methods[-1] if methods else None
    
    return {
        'total_predictions_checked': sum(m['total'] for m in methods),
        'methods': methods,
        'best_method': best,
        'worst_method': worst,
        'overall_hit_rate': round(
            sum(m['hits'] for m in methods) / max(sum(m['total'] for m in methods), 1) * 100, 1
        )
    }
