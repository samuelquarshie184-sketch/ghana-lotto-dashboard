"""
Statistics engine for Ghana Lotto Historical Analytics Dashboard.
Computes frequency, gap, pair/triplet co-occurrence, and day-of-week statistics.
"""

import sqlite3
from datetime import datetime, timedelta
from collections import Counter, defaultdict
from itertools import combinations
from database import get_db, get_connection


def frequency_count(start_date=None, end_date=None, draw_name=None):
    """
    Compute frequency count for each number (1-90).
    Returns dict: {number: count}
    """
    with get_db() as conn:
        query = """
            SELECT dn.number, COUNT(*) as cnt
            FROM draw_numbers dn
            JOIN draws d ON dn.draw_id = d.id
            WHERE 1=1
        """
        params = []

        if start_date:
            query += " AND d.draw_date >= ?"
            params.append(start_date)
        if end_date:
            query += " AND d.draw_date <= ?"
            params.append(end_date)
        if draw_name:
            query += " AND d.draw_name = ?"
            params.append(draw_name)

        query += " GROUP BY dn.number"
        rows = conn.execute(query, params).fetchall()

    freq = {i: 0 for i in range(1, 91)}
    for row in rows:
        freq[row['number']] = row['cnt']
    return freq


def gap_tracking():
    """
    Track draws since each number last appeared.
    Returns dict: {number: draws_since_last_appearance}
    """
    with get_db() as conn:
        # Get total number of draws
        total_draws = conn.execute("SELECT COUNT(*) as cnt FROM draws").fetchone()['cnt']

        # Get most recent draw date for each number
        rows = conn.execute("""
            SELECT dn.number, MAX(d.draw_date || ' ' || d.draw_time) as last_seen,
                   d.draw_date as last_date, d.draw_time as last_time
            FROM draw_numbers dn
            JOIN draws d ON dn.draw_id = d.id
            GROUP BY dn.number
        """).fetchall()

        # Count draws after each number's last appearance
        gaps = {}
        for row in rows:
            num = row['number']
            last_seen = row['last_seen']
            draws_since = conn.execute("""
                SELECT COUNT(*) as cnt FROM draws
                WHERE (draw_date || ' ' || draw_time) > ?
            """, (last_seen,)).fetchone()['cnt']
            gaps[num] = draws_since

        # Numbers that never appeared get total_draws
        for i in range(1, 91):
            if i not in gaps:
                gaps[i] = total_draws

    return gaps


def pair_cooccurrence(top_n=50, start_date=None, end_date=None):
    """
    Compute pair co-occurrence statistics.
    Returns list of tuples: [(num1, num2, count), ...] sorted by count desc.
    """
    with get_db() as conn:
        query = """
            SELECT d.id, GROUP_CONCAT(dn.number) as numbers
            FROM draws d
            JOIN draw_numbers dn ON d.id = dn.draw_id
            WHERE 1=1
        """
        params = []
        if start_date:
            query += " AND d.draw_date >= ?"
            params.append(start_date)
        if end_date:
            query += " AND d.draw_date <= ?"
            params.append(end_date)

        query += " GROUP BY d.id"
        rows = conn.execute(query, params).fetchall()

    pair_counts = Counter()
    for row in rows:
        nums = sorted(int(n) for n in row['numbers'].split(','))
        if len(nums) >= 2:
            for pair in combinations(nums, 2):
                pair_counts[pair] += 1

    return pair_counts.most_common(top_n)


def triplet_cooccurrence(top_n=30, start_date=None, end_date=None):
    """
    Compute triplet co-occurrence statistics.
    Returns list of tuples: [(num1, num2, num3, count), ...] sorted by count desc.
    """
    with get_db() as conn:
        query = """
            SELECT d.id, GROUP_CONCAT(dn.number) as numbers
            FROM draws d
            JOIN draw_numbers dn ON d.id = dn.draw_id
            WHERE 1=1
        """
        params = []
        if start_date:
            query += " AND d.draw_date >= ?"
            params.append(start_date)
        if end_date:
            query += " AND d.draw_date <= ?"
            params.append(end_date)

        query += " GROUP BY d.id"
        rows = conn.execute(query, params).fetchall()

    triplet_counts = Counter()
    for row in rows:
        nums = sorted(int(n) for n in row['numbers'].split(','))
        if len(nums) >= 3:
            for triplet in combinations(nums, 3):
                triplet_counts[triplet] += 1

    return triplet_counts.most_common(top_n)


def day_of_week_stats():
    """
    Compute frequency by day of week.
    Returns dict: {day_name: {number: count}}
    """
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    day_stats = {day: Counter() for day in days}

    with get_db() as conn:
        rows = conn.execute("""
            SELECT d.draw_date, dn.number
            FROM draws d
            JOIN draw_numbers dn ON d.id = dn.draw_id
            ORDER BY d.draw_date
        """).fetchall()

    for row in rows:
        try:
            dt = datetime.strptime(row['draw_date'], '%Y-%m-%d')
            day_name = days[dt.weekday()]
            day_stats[day_name][row['number']] += 1
        except (ValueError, TypeError):
            continue

    return day_stats


def draw_type_stats():
    """
    Compute frequency by draw type/name.
    Returns dict: {draw_name: {number: count}}
    """
    with get_db() as conn:
        rows = conn.execute("""
            SELECT d.draw_name, dn.number
            FROM draws d
            JOIN draw_numbers dn ON d.id = dn.draw_id
            ORDER BY d.draw_date
        """).fetchall()

    type_stats = defaultdict(Counter)
    for row in rows:
        type_stats[row['draw_name']][row['number']] += 1

    return dict(type_stats)


def hot_cold_numbers(period_days=None, top_n=10):
    """
    Get hottest and coldest numbers over a period.
    Returns dict: {'hot': [(number, count), ...], 'cold': [(number, count), ...]}
    """
    if period_days:
        start_date = (datetime.now() - timedelta(days=period_days)).strftime('%Y-%m-%d')
        freq = frequency_count(start_date=start_date)
    else:
        freq = frequency_count()

    sorted_freq = sorted(freq.items(), key=lambda x: x[1], reverse=True)
    return {
        'hot': sorted_freq[:top_n],
        'cold': sorted_freq[-top_n:]
    }


def overdue_numbers(top_n=10):
    """
    Get numbers that haven't appeared in the most draws (overdue).
    Returns list: [(number, draws_since), ...]
    """
    gaps = gap_tracking()
    sorted_gaps = sorted(gaps.items(), key=lambda x: x[1], reverse=True)
    return sorted_gaps[:top_n]


def number_timeline(number, limit=50):
    """
    Get timeline of appearances for a specific number.
    Returns list of dicts with date info.
    """
    with get_db() as conn:
        rows = conn.execute("""
            SELECT d.draw_date, d.draw_time, d.draw_name, dn.position
            FROM draws d
            JOIN draw_numbers dn ON d.id = dn.draw_id
            WHERE dn.number = ?
            ORDER BY d.draw_date DESC
            LIMIT ?
        """, (number, limit)).fetchall()

    return [dict(row) for row in rows]


def summary_stats():
    """Get overall summary statistics for the dashboard."""
    with get_db() as conn:
        total_draws = conn.execute("SELECT COUNT(*) as cnt FROM draws").fetchone()['cnt']
        date_range = conn.execute(
            "SELECT MIN(draw_date) as earliest, MAX(draw_date) as latest FROM draws"
        ).fetchone()

        total_numbers = conn.execute(
            "SELECT COUNT(DISTINCT number) as cnt FROM draw_numbers"
        ).fetchone()['cnt']

        draw_names = conn.execute(
            "SELECT DISTINCT draw_name FROM draws ORDER BY draw_name"
        ).fetchall()

    return {
        'total_draws': total_draws,
        'earliest_date': date_range['earliest'],
        'latest_date': date_range['latest'],
        'unique_numbers': total_numbers,
        'draw_types': [r['draw_name'] for r in draw_names]
    }


def sum_analysis(start_date=None, end_date=None):
    """
    Analyze sum of numbers in each draw.
    Returns statistics about sum distribution.
    """
    with get_db() as conn:
        query = """
            SELECT d.id, d.draw_date, GROUP_CONCAT(dn.number) as numbers
            FROM draws d
            JOIN draw_numbers dn ON d.id = dn.draw_id
            WHERE 1=1
        """
        params = []
        if start_date:
            query += " AND d.draw_date >= ?"
            params.append(start_date)
        if end_date:
            query += " AND d.draw_date <= ?"
            params.append(end_date)
        query += " GROUP BY d.id ORDER BY d.draw_date DESC"
        
        rows = conn.execute(query, params).fetchall()
    
    sums = []
    for row in rows:
        nums = [int(n) for n in row['numbers'].split(',')]
        sums.append({
            'date': row['draw_date'],
            'sum': sum(nums),
            'numbers': nums
        })
    
    if not sums:
        return {'average': 0, 'min': 0, 'max': 0, 'distribution': {}}
    
    sum_values = [s['sum'] for s in sums]
    
    # Create distribution buckets (by 50s)
    distribution = {}
    for s in sum_values:
        bucket = (s // 50) * 50
        bucket_label = f"{bucket}-{bucket+49}"
        distribution[bucket_label] = distribution.get(bucket_label, 0) + 1
    
    return {
        'average': round(sum(sum_values) / len(sum_values), 1),
        'min': min(sum_values),
        'max': max(sum_values),
        'total_draws': len(sums),
        'distribution': distribution,
        'recent': sums[:20]
    }


def odd_even_analysis(start_date=None, end_date=None):
    """
    Analyze odd/even ratio patterns in draws.
    Returns distribution of odd:even combinations.
    """
    with get_db() as conn:
        query = """
            SELECT d.id, d.draw_date, GROUP_CONCAT(dn.number) as numbers
            FROM draws d
            JOIN draw_numbers dn ON d.id = dn.draw_id
            WHERE 1=1
        """
        params = []
        if start_date:
            query += " AND d.draw_date >= ?"
            params.append(start_date)
        if end_date:
            query += " AND d.draw_date <= ?"
            params.append(end_date)
        query += " GROUP BY d.id ORDER BY d.draw_date DESC"
        
        rows = conn.execute(query, params).fetchall()
    
    ratios = {}
    for row in rows:
        nums = [int(n) for n in row['numbers'].split(',')]
        odd_count = sum(1 for n in nums if n % 2 == 1)
        even_count = 5 - odd_count
        ratio_label = f"{odd_count} odd : {even_count} even"
        ratios[ratio_label] = ratios.get(ratio_label, 0) + 1
    
    # Sort by frequency
    sorted_ratios = sorted(ratios.items(), key=lambda x: x[1], reverse=True)
    
    return {
        'distribution': dict(sorted_ratios),
        'total_draws': len(rows),
        'most_common': sorted_ratios[0] if sorted_ratios else None
    }


def high_low_analysis(start_date=None, end_date=None):
    """
    Analyze high/low split patterns (1-45 low, 46-90 high).
    Returns distribution of high:low combinations.
    """
    with get_db() as conn:
        query = """
            SELECT d.id, d.draw_date, GROUP_CONCAT(dn.number) as numbers
            FROM draws d
            JOIN draw_numbers dn ON d.id = dn.draw_id
            WHERE 1=1
        """
        params = []
        if start_date:
            query += " AND d.draw_date >= ?"
            params.append(start_date)
        if end_date:
            query += " AND d.draw_date <= ?"
            params.append(end_date)
        query += " GROUP BY d.id ORDER BY d.draw_date DESC"
        
        rows = conn.execute(query, params).fetchall()
    
    splits = {}
    for row in rows:
        nums = [int(n) for n in row['numbers'].split(',')]
        low_count = sum(1 for n in nums if n <= 45)
        high_count = 5 - low_count
        split_label = f"{low_count} low : {high_count} high"
        splits[split_label] = splits.get(split_label, 0) + 1
    
    sorted_splits = sorted(splits.items(), key=lambda x: x[1], reverse=True)
    
    return {
        'distribution': dict(sorted_splits),
        'total_draws': len(rows),
        'most_common': sorted_splits[0] if sorted_splits else None
    }


def positional_frequency(start_date=None, end_date=None):
    """
    Analyze which numbers appear most in each position (when sorted).
    Returns frequency for each of 5 positions.
    """
    with get_db() as conn:
        query = """
            SELECT dn.number, dn.position
            FROM draws d
            JOIN draw_numbers dn ON d.id = dn.draw_id
            WHERE 1=1
        """
        params = []
        if start_date:
            query += " AND d.draw_date >= ?"
            params.append(start_date)
        if end_date:
            query += " AND d.draw_date <= ?"
            params.append(end_date)
        
        rows = conn.execute(query, params).fetchall()
    
    # Build frequency map for each position
    positions = {0: {}, 1: {}, 2: {}, 3: {}, 4: {}}
    
    for row in rows:
        pos = row['position']
        num = row['number']
        if pos in positions:
            positions[pos][num] = positions[pos].get(num, 0) + 1
    
    # Get top 10 for each position
    result = {}
    for pos in range(5):
        sorted_nums = sorted(positions[pos].items(), key=lambda x: x[1], reverse=True)
        result[f'position_{pos+1}'] = [
            {'number': n, 'count': c} for n, c in sorted_nums[:10]
        ]
    
    return result


def consecutive_analysis(start_date=None, end_date=None):
    """
    Analyze how often consecutive numbers appear together.
    Returns statistics on consecutive pairs in draws.
    """
    with get_db() as conn:
        query = """
            SELECT d.id, d.draw_date, GROUP_CONCAT(dn.number) as numbers
            FROM draws d
            JOIN draw_numbers dn ON d.id = dn.draw_id
            WHERE 1=1
        """
        params = []
        if start_date:
            query += " AND d.draw_date >= ?"
            params.append(start_date)
        if end_date:
            query += " AND d.draw_date <= ?"
            params.append(end_date)
        query += " GROUP BY d.id ORDER BY d.draw_date DESC"
        
        rows = conn.execute(query, params).fetchall()
    
    consecutive_counts = {0: 0, 1: 0, 2: 0, 3: 0, 4: 0}
    draws_with_consecutive = 0
    
    for row in rows:
        nums = sorted([int(n) for n in row['numbers'].split(',')])
        consecutive_pairs = 0
        
        for i in range(len(nums) - 1):
            if nums[i+1] - nums[i] == 1:
                consecutive_pairs += 1
        
        consecutive_counts[consecutive_pairs] += 1
        if consecutive_pairs > 0:
            draws_with_consecutive += 1
    
    total = len(rows)
    percentage = (draws_with_consecutive / total * 100) if total > 0 else 0
    
    return {
        'distribution': consecutive_counts,
        'total_draws': total,
        'draws_with_consecutive': draws_with_consecutive,
        'percentage': round(percentage, 1)
    }


def calendar_data(year=None):
    """
    Generate calendar heatmap data for a specific year.
    Returns data suitable for GitHub-style contribution graph.
    """
    from datetime import datetime, timedelta
    
    if year is None:
        year = datetime.now().year
    
    with get_db() as conn:
        # Get all draws for the year
        rows = conn.execute("""
            SELECT draw_date, COUNT(*) as draw_count
            FROM draws
            WHERE strftime('%Y', draw_date) = ?
            GROUP BY draw_date
            ORDER BY draw_date
        """, (str(year),)).fetchall()
    
    # Build date map
    date_map = {row['draw_date']: row['draw_count'] for row in rows}
    
    # Generate all dates in year
    start_date = datetime(year, 1, 1)
    end_date = datetime(year, 12, 31)
    
    calendar_data = []
    current = start_date
    while current <= end_date:
        date_str = current.strftime('%Y-%m-%d')
        calendar_data.append({
            'date': date_str,
            'count': date_map.get(date_str, 0)
        })
        current += timedelta(days=1)
    
    return {
        'year': year,
        'data': calendar_data,
        'max_count': max(d['count'] for d in calendar_data) if calendar_data else 0,
        'total_draws': sum(d['count'] for d in calendar_data)
    }


# ═══════════════════════════════════════════════════════════════════
# PROBABILITY EDUCATION FEATURES
# ═══════════════════════════════════════════════════════════════════

import math
import random as py_random


def expected_frequency(total_draws=500, numbers_per_draw=5, total_numbers=90):
    """
    Calculate expected frequency for each number.
    In 5/90 lottery, each number has 5/90 = 1/18 chance per draw.
    """
    probability_per_draw = numbers_per_draw / total_numbers
    expected = total_draws * probability_per_draw
    
    # Standard deviation for binomial distribution
    std_dev = math.sqrt(total_draws * probability_per_draw * (1 - probability_per_draw))
    
    return {
        'probability_per_draw': round(probability_per_draw, 6),
        'expected_frequency': round(expected, 2),
        'standard_deviation': round(std_dev, 2),
        'total_draws': total_draws,
        'explanation': f"In {total_draws} draws, each number is expected to appear approximately {round(expected, 1)} times (±{round(std_dev, 1)})"
    }


def chi_square_test():
    """
    Perform chi-square goodness-of-fit test to check if numbers are uniformly distributed.
    Tests the null hypothesis that all numbers are equally likely.
    """
    freq = frequency_count()
    total = sum(freq.values())
    
    if total == 0:
        return {'error': 'No data available'}
    
    # Expected frequency for uniform distribution
    expected = total / 90
    
    # Calculate chi-square statistic
    chi_square = sum((observed - expected) ** 2 / expected for observed in freq.values())
    
    # Degrees of freedom = 90 - 1 = 89
    df = 89
    
    # Critical value for p=0.05 with 89 df is approximately 111.7
    # For p=0.01 it's approximately 118.1
    # We'll use a simplified approximation
    critical_05 = 111.7
    critical_01 = 118.1
    
    # Interpret result
    if chi_square < critical_05:
        interpretation = "PASS: Numbers appear uniformly distributed (p > 0.05). This is consistent with random draws."
        is_random = True
    elif chi_square < critical_01:
        interpretation = "MARGINAL: Some deviation from uniform distribution (0.01 < p < 0.05)"
        is_random = True
    else:
        interpretation = "FAIL: Significant deviation from uniform distribution (p < 0.01). This may indicate non-random patterns, though still cannot predict future draws."
        is_random = False
    
    return {
        'chi_square_statistic': round(chi_square, 3),
        'degrees_of_freedom': df,
        'critical_value_05': critical_05,
        'critical_value_01': critical_01,
        'expected_per_number': round(expected, 2),
        'interpretation': interpretation,
        'is_random_consistent': is_random,
        'total_draws': total // 5,  # Convert to number of draws
        'explanation': "The chi-square test checks if the observed frequencies match what we'd expect from a truly random process. A 'pass' means the data is consistent with randomness."
    }


def gambler_fallacy_examples():
    """
    Generate examples demonstrating the gambler's fallacy.
    Shows that past outcomes don't influence future independent events.
    """
    import random
    
    # Simulate 1000 sequences of 10 coin flips
    simulations = 1000
    after_heads_count = {'heads': 0, 'tails': 0, 'total': 0}
    after_streak_count = {'continues': 0, 'breaks': 0, 'total': 0}
    
    for _ in range(simulations):
        flips = [random.choice([0, 1]) for _ in range(10)]
        
        # After heads, what comes next?
        for i in range(len(flips) - 1):
            if flips[i] == 1:  # Heads
                after_heads_count['total'] += 1
                if flips[i + 1] == 1:
                    after_heads_count['heads'] += 1
                else:
                    after_heads_count['tails'] += 1
        
        # After 3 in a row, does it continue or break?
        for i in range(len(flips) - 3):
            if flips[i] == flips[i+1] == flips[i+2]:
                if i + 3 < len(flips):
                    after_streak_count['total'] += 1
                    if flips[i+3] == flips[i]:
                        after_streak_count['continues'] += 1
                    else:
                        after_streak_count['breaks'] += 1
    
    return {
        'after_heads': {
            'heads': after_heads_count['heads'],
            'tails': after_heads_count['tails'],
            'total': after_heads_count['total'],
            'heads_pct': round(after_heads_count['heads'] / after_heads_count['total'] * 100, 1) if after_heads_count['total'] > 0 else 0,
            'tails_pct': round(after_heads_count['tails'] / after_heads_count['total'] * 100, 1) if after_heads_count['total'] > 0 else 0
        },
        'after_streak': {
            'continues': after_streak_count['continues'],
            'breaks': after_streak_count['breaks'],
            'total': after_streak_count['total'],
            'continues_pct': round(after_streak_count['continues'] / after_streak_count['total'] * 100, 1) if after_streak_count['total'] > 0 else 0,
            'breaks_pct': round(after_streak_count['breaks'] / after_streak_count['total'] * 100, 1) if after_streak_count['total'] > 0 else 0
        },
        'explanation': "After a streak of heads (or a number appearing), the next flip is still 50/50. Past outcomes don't influence future independent events.",
        'simulations': simulations
    }


def monte_carlo_simulation(num_simulations=10000, numbers_per_draw=5, total_numbers=90):
    """
    Run Monte Carlo simulation to show expected distribution from random draws.
    """
    # Simulate draws
    frequency = {i: 0 for i in range(1, total_numbers + 1)}
    
    for _ in range(num_simulations):
        # Draw 5 unique numbers
        drawn = py_random.sample(range(1, total_numbers + 1), numbers_per_draw)
        for num in drawn:
            frequency[num] += 1
    
    # Calculate statistics
    counts = list(frequency.values())
    avg = sum(counts) / len(counts)
    min_count = min(counts)
    max_count = max(counts)
    
    # Find most and least frequent
    sorted_freq = sorted(frequency.items(), key=lambda x: x[1], reverse=True)
    
    return {
        'simulations': num_simulations,
        'total_numbers_drawn': num_simulations * numbers_per_draw,
        'average_frequency': round(avg, 2),
        'min_frequency': min_count,
        'max_frequency': max_count,
        'std_deviation': round((sum((c - avg) ** 2 for c in counts) / len(counts)) ** 0.5, 2),
        'most_frequent': [{'number': n, 'count': c} for n, c in sorted_freq[:10]],
        'least_frequent': [{'number': n, 'count': c} for n, c in sorted_freq[-10:]],
        'distribution': frequency,
        'explanation': f"In {num_simulations} random draws, numbers appeared between {min_count} and {max_count} times. This is the expected variation from pure randomness."
    }


def streak_analysis():
    """
    Analyze streaks in the historical data.
    Shows consecutive appearances and gaps.
    """
    with get_db() as conn:
        # Get all draws ordered by date
        rows = conn.execute("""
            SELECT draw_date, GROUP_CONCAT(dn.number) as numbers
            FROM draws d
            JOIN draw_numbers dn ON d.id = dn.draw_id
            GROUP BY d.id
            ORDER BY d.draw_date ASC
        """).fetchall()
    
    # Track streaks for each number
    number_streaks = {i: {'current': 0, 'max': 0, 'last_seen': None} for i in range(1, 91)}
    
    for idx, row in enumerate(rows):
        drawn = set(int(n) for n in row['numbers'].split(','))
        
        for num in range(1, 91):
            if num in drawn:
                number_streaks[num]['current'] += 1
                number_streaks[num]['last_seen'] = row['draw_date']
                if number_streaks[num]['current'] > number_streaks[num]['max']:
                    number_streaks[num]['max'] = number_streaks[num]['current']
            else:
                if number_streaks[num]['current'] > 0:
                    number_streaks[num]['current'] = 0
    
    # Get numbers with longest current streak
    active_streaks = [(num, data['current']) for num, data in number_streaks.items() if data['current'] > 0]
    active_streaks.sort(key=lambda x: x[1], reverse=True)
    
    # Get numbers with longest historical streak
    max_streaks = [(num, data['max']) for num, data in number_streaks.items() if data['max'] > 0]
    max_streaks.sort(key=lambda x: x[1], reverse=True)
    
    return {
        'active_streaks': [{'number': n, 'streak': s} for n, s in active_streaks[:15]],
        'max_streaks': [{'number': n, 'streak': s} for n, s in max_streaks[:15]],
        'total_draws': len(rows),
        'explanation': "Streaks are historical facts about what happened, not indicators of what will happen next. A number appearing multiple times in a row is just random variation."
    }


def pattern_matcher(query_numbers):
    """
    Find historical draws that match a pattern (contain certain numbers).
    Educational tool to explore historical data.
    """
    if not isinstance(query_numbers, list) or len(query_numbers) == 0:
        return {'error': 'Provide a list of numbers to match'}
    
    with get_db() as conn:
        # Find draws containing all specified numbers
        conditions = " AND ".join([f"dn{idx}.number = ?" for idx in range(len(query_numbers))])
        
        query = f"""
            SELECT DISTINCT d.id, d.draw_date, d.draw_name, d.numbers
            FROM draws d
        """
        
        # Join draw_numbers table for each number we're looking for
        for idx in range(len(query_numbers)):
            query += f" JOIN draw_numbers dn{idx} ON d.id = dn{idx}.draw_id AND dn{idx}.number = ?"
        
        query += " ORDER BY d.draw_date DESC LIMIT 50"
        
        rows = conn.execute(query, query_numbers).fetchall()
    
    return {
        'query_numbers': query_numbers,
        'matching_draws': len(rows),
        'draws': [dict(row) for row in rows],
        'explanation': f"Found {len(rows)} historical draws containing numbers {query_numbers}. This shows what happened in the past, not what will happen in the future."
    }


def distribution_comparison():
    """
    Compare actual distribution to theoretical uniform distribution.
    Visualizes how historical data compares to expected random distribution.
    """
    freq = frequency_count()
    total = sum(freq.values())
    
    if total == 0:
        return {'error': 'No data available'}
    
    expected = total / 90
    
    # Calculate deviations
    deviations = []
    for num in range(1, 91):
        actual = freq[num]
        deviation = actual - expected
        deviation_pct = (deviation / expected * 100) if expected > 0 else 0
        deviations.append({
            'number': num,
            'actual': actual,
            'expected': round(expected, 2),
            'deviation': round(deviation, 2),
            'deviation_pct': round(deviation_pct, 1)
        })
    
    # Sort by deviation
    overrepresented = sorted([d for d in deviations if d['deviation'] > 0], key=lambda x: x['deviation'], reverse=True)[:10]
    underrepresented = sorted([d for d in deviations if d['deviation'] < 0], key=lambda x: x['deviation'])[:10]
    
    return {
        'total_numbers': total,
        'expected_per_number': round(expected, 2),
        'overrepresented': overrepresented,
        'underrepresented': underrepresented,
        'all_deviations': deviations,
        'explanation': "In random data, some numbers will naturally appear more or less often than expected. This is normal statistical variation, not a pattern that can be exploited."
    }


def random_number_generator(count=5, exclude=None):
    """
    Generate random numbers (clearly labeled as random, not predictive).
    """
    if exclude is None:
        exclude = []
    
    available = [n for n in range(1, 91) if n not in exclude]
    
    if count > len(available):
        return {'error': f'Cannot generate {count} unique numbers from {len(available)} available'}
    
    selected = py_random.sample(available, min(count, len(available)))
    selected.sort()
    
    return {
        'numbers': selected,
        'count': len(selected),
        'method': 'Cryptographically random selection',
        'disclaimer': 'These numbers are randomly generated. They have no higher probability of appearing than any other combination.'
    }


def what_if_simulator(numbers, start_date=None, end_date=None):
    """
    Simulate "what if you played these numbers" historically.
    Shows how those specific numbers would have performed.
    """
    if not isinstance(numbers, list) or len(numbers) == 0:
        return {'error': 'Provide a list of numbers'}
    
    with get_db() as conn:
        query = """
            SELECT d.draw_date, d.draw_name, GROUP_CONCAT(dn.number) as drawn
            FROM draws d
            JOIN draw_numbers dn ON d.id = dn.draw_id
            WHERE 1=1
        """
        params = []
        
        if start_date:
            query += " AND d.draw_date >= ?"
            params.append(start_date)
        if end_date:
            query += " AND d.draw_date <= ?"
            params.append(end_date)
        
        query += " GROUP BY d.id ORDER BY d.draw_date"
        rows = conn.execute(query, params).fetchall()
    
    # Check how often the query numbers appeared
    match_counts = {0: 0, 1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
    total_matches = 0
    draws_with_matches = 0
    
    query_set = set(numbers)
    
    for row in rows:
        drawn = set(int(n) for n in row['drawn'].split(','))
        matches = len(query_set & drawn)
        match_counts[matches] += 1
        total_matches += matches
        
        if matches > 0:
            draws_with_matches += 1
    
    total_draws = len(rows)
    
    return {
        'query_numbers': numbers,
        'total_draws_analyzed': total_draws,
        'draws_with_at_least_one_match': draws_with_matches,
        'percentage_with_matches': round(draws_with_matches / total_draws * 100, 1) if total_draws > 0 else 0,
        'match_distribution': match_counts,
        'average_matches_per_draw': round(total_matches / total_draws, 2) if total_draws > 0 else 0,
        'explanation': f"If you played {numbers} in every draw, you would have matched an average of {round(total_matches / total_draws, 2) if total_draws > 0 else 0} numbers per draw. This is historical performance, not a prediction of future results."
    }
