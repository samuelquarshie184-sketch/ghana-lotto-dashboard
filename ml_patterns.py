"""
Machine Learning Pattern Detection
Finds real correlations and patterns in historical draw data
NOT for predictions - for educational insights only
"""

import sqlite3
from collections import Counter, defaultdict
from datetime import datetime


def get_draw_type_patterns():
    """
    Analyze if certain numbers favor certain draw types
    Returns numbers that appear significantly more/less in specific draw types
    """
    from database import get_db
    
    with get_db() as conn:
        # Get all draws grouped by type
        draws_by_type = defaultdict(list)
        rows = conn.execute("""
            SELECT d.draw_name, dn.number
            FROM draws d
            JOIN draw_numbers dn ON d.id = dn.draw_id
        """).fetchall()
        
        for row in rows:
            draws_by_type[row['draw_name']].append(row['number'])
    
    # Get overall frequency
    overall_freq = Counter()
    for nums in draws_by_type.values():
        overall_freq.update(nums)
    
    total_draws = sum(overall_freq.values())
    expected_freq = {num: count / total_draws for num, count in overall_freq.items()}
    
    # Find patterns per draw type
    patterns = {}
    for draw_type, numbers in draws_by_type.items():
        type_freq = Counter(numbers)
        type_total = len(numbers)
        
        # Find overrepresented numbers
        overrepresented = []
        underrepresented = []
        
        for num in range(1, 91):
            expected = expected_freq.get(num, 0) * type_total
            actual = type_freq.get(num, 0)
            
            if expected > 0:
                ratio = actual / expected
                if ratio > 1.3:  # 30% more than expected
                    overrepresented.append({
                        'number': num,
                        'actual': actual,
                        'expected': round(expected, 1),
                        'ratio': round(ratio, 2)
                    })
                elif ratio < 0.7:  # 30% less than expected
                    underrepresented.append({
                        'number': num,
                        'actual': actual,
                        'expected': round(expected, 1),
                        'ratio': round(ratio, 2)
                    })
        
        patterns[draw_type] = {
            'total_draws': type_total,
            'overrepresented': sorted(overrepresented, key=lambda x: x['ratio'], reverse=True)[:10],
            'underrepresented': sorted(underrepresented, key=lambda x: x['ratio'])[:10]
        }
    
    return patterns


def get_day_of_week_patterns():
    """
    Analyze if certain numbers favor certain days of the week
    """
    from database import get_db
    
    with get_db() as conn:
        rows = conn.execute("""
            SELECT d.draw_date, dn.number
            FROM draws d
            JOIN draw_numbers dn ON d.id = dn.draw_id
            ORDER BY d.draw_date
        """).fetchall()
    
    # Group by day of week
    day_freq = defaultdict(Counter)
    day_total = defaultdict(int)
    
    day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    for row in rows:
        try:
            date = datetime.strptime(row['draw_date'], '%Y-%m-%d')
            day = date.strftime('%A')
            day_freq[day][row['number']] += 1
            day_total[day] += 1
        except:
            continue
    
    # Get overall frequency
    overall = Counter()
    for counter in day_freq.values():
        overall.update(counter)
    
    total = sum(overall.values())
    expected = {num: count / total for num, count in overall.items()}
    
    # Find patterns
    patterns = {}
    for day in day_names:
        if day not in day_freq:
            continue
        
        freq = day_freq[day]
        total_for_day = day_total[day]
        
        overrepresented = []
        underrepresented = []
        
        for num in range(1, 91):
            exp = expected.get(num, 0) * total_for_day
            actual = freq.get(num, 0)
            
            if exp > 0:
                ratio = actual / exp
                if ratio > 1.3:
                    overrepresented.append({
                        'number': num,
                        'actual': actual,
                        'expected': round(exp, 1),
                        'ratio': round(ratio, 2)
                    })
                elif ratio < 0.7:
                    underrepresented.append({
                        'number': num,
                        'actual': actual,
                        'expected': round(exp, 1),
                        'ratio': round(ratio, 2)
                    })
        
        patterns[day] = {
            'total_draws': total_for_day,
            'overrepresented': sorted(overrepresented, key=lambda x: x['ratio'], reverse=True)[:10],
            'underrepresented': sorted(underrepresented, key=lambda x: x['ratio'])[:10]
        }
    
    return patterns


def get_consecutive_pair_patterns():
    """
    Find pairs of numbers that appear together significantly more than expected
    """
    from database import get_db
    
    with get_db() as conn:
        rows = conn.execute("""
            SELECT d.id, GROUP_CONCAT(dn.number) as numbers
            FROM draws d
            JOIN draw_numbers dn ON d.id = dn.draw_id
            GROUP BY d.id
        """).fetchall()
    
    # Count pair co-occurrences
    pair_counts = Counter()
    total_draws = len(rows)
    
    for row in rows:
        nums = sorted([int(n) for n in row['numbers'].split(',')])
        for i in range(len(nums)):
            for j in range(i+1, len(nums)):
                pair_counts[(nums[i], nums[j])] += 1
    
    # Calculate expected frequency
    # Each number appears in 5/90 of draws
    # Expected pair frequency = (5/90) * (4/89) * total_draws
    expected_pair_freq = (5/90) * (4/89) * total_draws
    
    # Find significantly overrepresented pairs
    strong_pairs = []
    for pair, count in pair_counts.most_common(100):
        if count >= expected_pair_freq * 1.5:  # 50% more than expected
            strong_pairs.append({
                'number1': pair[0],
                'number2': pair[1],
                'actual': count,
                'expected': round(expected_pair_freq, 2),
                'ratio': round(count / expected_pair_freq, 2)
            })
    
    return {
        'total_draws_analyzed': total_draws,
        'expected_pair_frequency': round(expected_pair_freq, 2),
        'strong_pairs': strong_pairs[:20]
    }


def get_number_streak_patterns():
    """
    Find numbers that have appeared in consecutive draws more than expected
    """
    from database import get_db
    
    with get_db() as conn:
        rows = conn.execute("""
            SELECT d.draw_date, GROUP_CONCAT(dn.number) as numbers
            FROM draws d
            JOIN draw_numbers dn ON d.id = dn.draw_id
            ORDER BY d.draw_date DESC
        """).fetchall()
    
    # Track streaks
    current_streaks = defaultdict(int)
    max_streaks = defaultdict(int)
    
    for row in rows:
        nums = set(int(n) for n in row['numbers'].split(','))
        
        for num in range(1, 91):
            if num in nums:
                current_streaks[num] += 1
                max_streaks[num] = max(max_streaks[num], current_streaks[num])
            else:
                current_streaks[num] = 0
    
    # Find numbers with unusually long streaks
    # Expected max streak for random = log2(total_draws) ≈ 9 for 543 draws
    import math
    expected_max_streak = math.log2(len(rows))
    
    long_streaks = []
    for num, streak in max_streaks.items():
        if streak >= expected_max_streak * 1.3:  # 30% longer than expected
            long_streaks.append({
                'number': num,
                'max_streak': streak,
                'expected': round(expected_max_streak, 1)
            })
    
    return {
        'total_draws': len(rows),
        'expected_max_streak': round(expected_max_streak, 1),
        'long_streaks': sorted(long_streaks, key=lambda x: x['max_streak'], reverse=True)[:15]
    }


def get_ml_summary():
    """Combined ML pattern summary"""
    return {
        'draw_type_patterns': get_draw_type_patterns(),
        'day_of_week_patterns': get_day_of_week_patterns(),
        'consecutive_pairs': get_consecutive_pair_patterns(),
        'number_streaks': get_number_streak_patterns(),
        'disclaimer': 'These are statistical patterns found in historical data. They do not predict future outcomes. Lottery draws are random and independent.'
    }


if __name__ == '__main__':
    print("=" * 70)
    print("  ML PATTERN DETECTION TEST")
    print("=" * 70)
    
    summary = get_ml_summary()
    
    print(f"\n[1] Draw Type Patterns:")
    for draw_type, data in summary['draw_type_patterns'].items():
        if data['overrepresented']:
            print(f"  {draw_type}: {len(data['overrepresented'])} overrepresented numbers")
    
    print(f"\n[2] Day of Week Patterns:")
    for day, data in summary['day_of_week_patterns'].items():
        if data['overrepresented']:
            print(f"  {day}: {len(data['overrepresented'])} overrepresented numbers")
    
    print(f"\n[3] Consecutive Pairs:")
    print(f"  Found {len(summary['consecutive_pairs']['strong_pairs'])} strong pairs")
    for pair in summary['consecutive_pairs']['strong_pairs'][:3]:
        print(f"    {pair['number1']}-{pair['number2']}: {pair['actual']}× (expected {pair['expected']}×)")
    
    print(f"\n[4] Number Streaks:")
    print(f"  Found {len(summary['number_streaks']['long_streaks'])} long streaks")
    for streak in summary['number_streaks']['long_streaks'][:3]:
        print(f"    Number {streak['number']}: {streak['max_streak']} consecutive draws (expected {streak['expected']})")
    
    print("\n" + "=" * 70)
    print("✅ ML PATTERN DETECTION COMPLETE")
    print("=" * 70)
