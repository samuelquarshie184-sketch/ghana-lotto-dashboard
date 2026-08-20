"""
Ghana Lotto Probability Engine
Real statistical analysis based on historical draws from 590mobile.com.gh
NOT predictions — statistical analysis of historical data only.
"""

import sqlite3
import math
from collections import Counter, defaultdict
from datetime import datetime, timedelta

from database import get_db, get_connection

# ═══ Actual Ghana NLA Draw Types from 590mobile.com.gh ═══
DRAW_TYPES = [
    'Sunday Aseda',
    'National Weekly',
    'Monday Special',
    'Monday Noon Rush',
    'Lucky Tuesday',
    'Fortune Tuesday',
    'Tuesday Noon Rush',
    'Midweek',
    'Wednesday Noon Rush',
    'Thursday Noon Rush',
    'Friday Bonanza',
    'Saturday Noon Rush'
]

# ═══ Core Data Fetching ═══

def get_all_draws(start_date=None, end_date=None, draw_type=None):
    """Get all historical draws with optional filters."""
    with get_db() as conn:
        query = """
            SELECT draw_date, draw_time, draw_name, numbers, bonus_number, draw_machine
            FROM draws
            WHERE 1=1
        """
        params = []
        if start_date:
            query += " AND draw_date >= ?"
            params.append(start_date)
        if end_date:
            query += " AND draw_date <= ?"
            params.append(end_date)
        if draw_type:
            query += " AND draw_name = ?"
            params.append(draw_type)
        query += " ORDER BY draw_date DESC"
        return conn.execute(query, params).fetchall()


def get_all_numbers_per_draw(start_date=None, end_date=None, draw_type=None):
    """Get numbers grouped by draw, ordered by date."""
    draws = get_all_draws(start_date, end_date, draw_type)
    results = []
    for d in draws:
        nums = [int(n.strip()) for n in d['numbers'].split(',') if n.strip().isdigit()]
        results.append({
            'date': d['draw_date'],
            'time': d['draw_time'],
            'type': d['draw_name'],
            'numbers': nums,
            'bonus': d['bonus_number']
        })
    return results


# ═══ 1. FREQUENCY PROBABILITY ═══

def number_frequency_prob(draw_type=None, last_n_draws=None):
    """
    Calculate how often each number (1-90) has appeared.
    Returns probability = appearances / total_draws
    """
    draws = get_all_numbers_per_draw(draw_type=draw_type)
    if last_n_draws:
        draws = draws[:last_n_draws]
    
    total_draws = len(draws)
    if total_draws == 0:
        return {'numbers': [], 'total_draws': 0}
    
    freq = Counter()
    for draw in draws:
        for n in draw['numbers']:
            freq[n] += 1
    
    results = []
    for num in range(1, 91):
        count = freq.get(num, 0)
        probability = count / total_draws
        results.append({
            'number': num,
            'appearances': count,
            'probability': round(probability, 6),
            'percentage': round(probability * 100, 3),
            'expected': round(total_draws * (5/90), 1)
        })
    
    # Sort by frequency
    results.sort(key=lambda x: x['appearances'], reverse=True)
    
    return {
        'numbers': results,
        'total_draws': total_draws,
        'hot_numbers': results[:10],
        'cold_numbers': results[-10:],
        'average_probability': round(1/90 * 5, 6)
    }


# ═══ 2. GAP PROBABILITY (How long since last appearance) ═══

def gap_probability(draw_type=None):
    """
    For each number, calculate how many draws since it last appeared.
    Numbers with large gaps are statistically "due" (but each draw is independent).
    """
    draws = get_all_numbers_per_draw(draw_type=draw_type)
    if not draws:
        return {'numbers': [], 'total_draws': 0}
    
    total_draws = len(draws)
    last_seen = {}
    
    for i, draw in enumerate(draws):
        for n in draw['numbers']:
            if n not in last_seen:
                last_seen[n] = i  # First time we see it (going backwards)
    
    results = []
    for num in range(1, 91):
        gap = last_seen.get(num, total_draws)
        # Expected gap for random = 90/5 = 18 draws
        expected_gap = 90 / 5
        overdue_factor = gap / expected_gap
        results.append({
            'number': num,
            'gap': gap,
            'expected_gap': round(expected_gap, 1),
            'overdue_factor': round(overdue_factor, 2),
            'status': 'very_overdue' if gap > expected_gap * 2 else 
                     'overdue' if gap > expected_gap * 1.5 else
                     'normal'
        })
    
    results.sort(key=lambda x: x['gap'], reverse=True)
    
    return {
        'numbers': results,
        'total_draws': total_draws,
        'most_overdue': results[:10],
        'expected_gap': 18
    }


# ═══ 3. PAIR CO-OCCURRENCE PROBABILITY ═══

def pair_probability(draw_type=None, min_count=2):
    """
    Calculate how often pairs of numbers appear together.
    """
    draws = get_all_numbers_per_draw(draw_type=draw_type)
    if not draws:
        return {'pairs': [], 'total_draws': 0}
    
    total_draws = len(draws)
    pair_counts = Counter()
    
    for draw in draws:
        nums = sorted(draw['numbers'])
        for i in range(len(nums)):
            for j in range(i+1, len(nums)):
                pair_counts[(nums[i], nums[j])] += 1
    
    results = []
    for pair, count in pair_counts.most_common():
        if count >= min_count:
            probability = count / total_draws
            results.append({
                'number1': pair[0],
                'number2': pair[1],
                'co_occurrences': count,
                'probability': round(probability, 6),
                'percentage': round(probability * 100, 3)
            })
    
    return {
        'pairs': results[:50],
        'total_draws': total_draws,
        'total_pairs_analyzed': len(pair_counts)
    }


# ══ 4. DRAW TYPE SPECIFIC ANALYSIS ═══

def draw_type_analysis():
    """
    Analyze each draw type separately — do certain numbers favor certain draw types?
    """
    draws = get_all_numbers_per_draw()
    
    by_type = defaultdict(lambda: {'total': 0, 'freq': Counter()})
    
    for draw in draws:
        dtype = draw['type']
        by_type[dtype]['total'] += 1
        for n in draw['numbers']:
            by_type[dtype]['freq'][n] += 1
    
    results = {}
    for dtype, data in by_type.items():
        total = data['total']
        freq = data['freq']
        
        # Top 10 numbers for this draw type
        top_numbers = []
        for num in range(1, 91):
            count = freq.get(num, 0)
            prob = count / total if total > 0 else 0
            top_numbers.append({
                'number': num,
                'appearances': count,
                'probability': round(prob, 6)
            })
        top_numbers.sort(key=lambda x: x['appearances'], reverse=True)
        
        results[dtype] = {
            'total_draws': total,
            'top_10': top_numbers[:10],
            'bottom_10': top_numbers[-10:]
        }
    
    return results


# ═══ 5. RECENT TRENDS (Last 10, 30, 50 draws) ═══

def recent_trends():
    """
    Compare recent performance vs long-term average.
    Numbers appearing more recently than expected.
    """
    draws = get_all_numbers_per_draw()
    if not draws:
        return {}
    
    windows = [10, 30, 50, 100]
    results = {}
    
    for window in windows:
        recent = draws[:window]
        total = len(recent)
        
        freq = Counter()
        for draw in recent:
            for n in draw['numbers']:
                freq[n] += 1
        
        # Compare to long-term average
        long_term = Counter()
        for draw in draws:
            for n in draw['numbers']:
                long_term[n] += 1
        
        long_term_avg = {n: c / len(draws) for n, c in long_term.items()}
        
        trending = []
        for num in range(1, 91):
            recent_count = freq.get(num, 0)
            recent_prob = recent_count / total
            long_prob = long_term_avg.get(num, 0)
            
            # Trending up if recent > long-term
            trend = recent_prob - long_prob
            
            trending.append({
                'number': num,
                'recent_appearances': recent_count,
                'recent_probability': round(recent_prob, 6),
                'long_term_probability': round(long_prob, 6),
                'trend': round(trend, 6),
                'trend_direction': 'up' if trend > 0.01 else 'down' if trend < -0.01 else 'stable'
            })
        
        trending.sort(key=lambda x: x['trend'], reverse=True)
        
        results[f'last_{window}'] = {
            'top_trending_up': trending[:10],
            'top_trending_down': trending[-10:],
            'total_draws': total
        }
    
    return results


# ══ 6. SUMMARY / DASHBOARD ══

def probability_summary(draw_type=None):
    """Combined probability summary for the dashboard."""
    freq = number_frequency_prob(draw_type=draw_type)
    gaps = gap_probability(draw_type=draw_type)
    pairs = pair_probability(draw_type=draw_type)
    trends = recent_trends()
    
    # Get total draws and date range
    draws = get_all_numbers_per_draw(draw_type=draw_type)
    total = len(draws)
    earliest = draws[-1]['date'] if draws else None
    latest = draws[0]['date'] if draws else None
    
    return {
        'total_draws': total,
        'date_range': {'earliest': earliest, 'latest': latest},
        'frequency': freq,
        'gaps': gaps,
        'pairs': pairs,
        'trends': trends,
        'draw_types_available': list(set(d['type'] for d in draws)),
        'disclaimer': 'This is statistical analysis of historical data. Lottery draws are random and independent. Past results do not influence future outcomes.'
    }
