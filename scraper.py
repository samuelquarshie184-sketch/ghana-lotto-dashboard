"""
Scraper module for Ghana Lotto Historical Analytics Dashboard.
Fetches draw results from public NLA-style lottery result sources.
Includes both historical import and live feed functionality.
"""

import requests
import re
import json
import time
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
from database import get_db, insert_draw, get_connection


# Known draw types for Ghana Lotto (NLA system)
DRAW_TYPES = [
    'National Weekly',
    'Monday Special', 
    'Mid Week',
    'Fortune Tuesday',
    'Lucky Tuesday',
    'Wednesday Weekly',
    'Thursday Bonus',
    'Friday Bonanza',
    'Super Jackpot',
    'General'
]

# Time slots commonly used
DRAW_TIMES = {
    'National Weekly': '16:00',
    'Monday Special': '19:00',
    'Mid Week': '16:00',
    'Fortune Tuesday': '19:00',
    'Lucky Tuesday': '16:00',
    'Wednesday Weekly': '16:00',
    'Thursday Bonus': '19:00',
    'Friday Bonanza': '19:00',
    'Super Jackpot': '19:00',
    'General': '16:00'
}

# User-Agent to mimic browser
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5'
}


def fetch_page(url, timeout=15):
    """Fetch a web page with error handling."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=timeout)
        resp.raise_for_status()
        return resp.text
    except requests.RequestException as e:
        print(f"[Scraper] Error fetching {url}: {e}")
        return None


def parse_nla_results(html, source_url=''):
    """
    Parse NLA-style lottery results from HTML.
    Attempts multiple parsing strategies since page formats vary.
    Returns list of dicts: [{date, time, name, numbers, bonus}, ...]
    """
    results = []
    soup = BeautifulSoup(html, 'lxml')

    # Strategy 1: Look for table-based results
    tables = soup.find_all('table')
    for table in tables:
        rows = table.find_all('tr')
        for row in rows:
            cells = row.find_all(['td', 'th'])
            text = ' '.join(cell.get_text(strip=True) for cell in cells)

            # Try to find date pattern
            date_match = re.search(r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2})', text)
            # Try to find number sequences (5 numbers between 1-90)
            numbers = re.findall(r'\b(\d{1,2})\b', text)
            numbers = [int(n) for n in numbers if 1 <= int(n) <= 90]

            if date_match and len(numbers) >= 5:
                date_str = normalize_date(date_match.group(1))
                results.append({
                    'date': date_str,
                    'time': DRAW_TIMES.get('General', '16:00'),
                    'name': 'General',
                    'numbers': numbers[:5],
                    'bonus': numbers[5] if len(numbers) > 5 else None
                })

    # Strategy 2: Look for structured div/span results
    result_divs = soup.find_all(class_=re.compile(r'result|draw|lotto|ball', re.I))
    for div in result_divs:
        text = div.get_text(separator=' ', strip=True)
        date_match = re.search(r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2})', text)
        numbers = re.findall(r'\b(\d{1,2})\b', text)
        numbers = [int(n) for n in numbers if 1 <= int(n) <= 90]

        if date_match and len(numbers) >= 5:
            date_str = normalize_date(date_match.group(1))
            results.append({
                'date': date_str,
                'time': DRAW_TIMES.get('General', '16:00'),
                'name': 'General',
                'numbers': numbers[:5],
                'bonus': numbers[5] if len(numbers) > 5 else None
            })

    return results


def normalize_date(date_str):
    """Normalize various date formats to YYYY-MM-DD."""
    for fmt in ['%Y-%m-%d', '%d/%m/%Y', '%d/%m/%y', '%m/%d/%Y', '%d-%m-%Y']:
        try:
            return datetime.strptime(date_str, fmt).strftime('%Y-%m-%d')
        except ValueError:
            continue
    return date_str


def guess_draw_name(text, date_str):
    """Try to guess the draw name from context."""
    text_lower = text.lower()
    
    if 'monday' in text_lower or 'mon special' in text_lower:
        return 'Monday Special'
    elif 'tuesday' in text_lower or 'lucky' in text_lower:
        return 'Lucky Tuesday'
    elif 'wednesday' in text_lower or 'mid week' in text_lower or 'midweek' in text_lower:
        return 'Mid Week'
    elif 'thursday' in text_lower or 'bonus' in text_lower:
        return 'Thursday Bonus'
    elif 'friday' in text_lower or 'bonanza' in text_lower:
        return 'Friday Bonanza'
    elif 'saturday' in text_lower or 'national' in text_lower:
        return 'National Weekly'
    elif 'sunday' in text_lower or 'super' in text_lower or 'jackpot' in text_lower:
        return 'Super Jackpot'
    
    try:
        dt = datetime.strptime(date_str, '%Y-%m-%d')
        day = dt.strftime('%A')
        day_map = {
            'Monday': 'Monday Special',
            'Tuesday': 'Lucky Tuesday',
            'Wednesday': 'Mid Week',
            'Thursday': 'Thursday Bonus',
            'Friday': 'Friday Bonanza',
            'Saturday': 'National Weekly',
            'Sunday': 'Super Jackpot'
        }
        return day_map.get(day, 'General')
    except:
        pass
    
    return 'General'


def scrape_ghanaweb_lotto():
    """Attempt to scrape from ghanaweb.com lotto results page."""
    url = "https://www.ghanaweb.com/GhanaHomePage/lottery/"
    html = fetch_page(url)
    if html:
        return parse_nla_results(html, url)
    return []


def scrape_nla_ghana():
    """Attempt to scrape from NLA Ghana results."""
    url = "https://nlaghana.com/results"
    html = fetch_page(url)
    if html:
        return parse_nla_results(html, url)
    return []


def import_historical_results(results_list):
    """Import a list of parsed results into the database."""
    imported = 0
    with get_db() as conn:
        for result in results_list:
            draw_id = insert_draw(
                conn,
                result['date'],
                result.get('time', ''),
                result.get('name', 'General'),
                result['numbers'],
                result.get('bonus'),
                result.get('machine', '')
            )
            if draw_id:
                imported += 1
    return imported


def cache_live_feed(source, data):
    """Cache raw live feed data for processing."""
    with get_db() as conn:
        conn.execute(
            "INSERT INTO live_feed (source, fetched_at, data) VALUES (?, ?, ?)",
            (source, datetime.now().isoformat(), json.dumps(data))
        )


def get_cached_live_feeds(limit=10):
    """Get recent cached live feeds."""
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM live_feed ORDER BY fetched_at DESC LIMIT ?",
            (limit,)
        ).fetchall()
    return [dict(r) for r in rows]


def generate_sample_data(num_draws=200):
    """Generate realistic sample historical data for testing/demo."""
    import random
    random.seed(42)

    results = []
    start_date = datetime(2023, 1, 1)

    schedule = {
        0: ['Monday Special'],
        1: ['Lucky Tuesday', 'Fortune Tuesday'],
        2: ['Mid Week', 'Wednesday Weekly'],
        3: ['Thursday Bonus'],
        4: ['Friday Bonanza'],
        5: ['National Weekly'],
        6: ['Super Jackpot']
    }

    current_date = start_date
    for _ in range(num_draws):
        dow = current_date.weekday()
        draw_types_for_day = schedule.get(dow, ['General'])

        for draw_type in draw_types_for_day:
            numbers = sorted(random.sample(range(1, 91), 5))
            bonus = random.randint(1, 90)
            while bonus in numbers:
                bonus = random.randint(1, 90)

            results.append({
                'date': current_date.strftime('%Y-%m-%d'),
                'time': DRAW_TIMES.get(draw_type, '16:00'),
                'name': draw_type,
                'numbers': numbers,
                'bonus': bonus,
                'machine': f'Machine-{random.choice(["A", "B", "C", "D"])}'
            })

        current_date += timedelta(days=1)
        if len(results) >= num_draws:
            break

    return results


def populate_with_sample_data():
    """Populate the database with sample data for demonstration."""
    results = generate_sample_data(500)
    count = import_historical_results(results)
    return count


# ═══════════════════════════════════════════════════════════════════
# LIVE SCRAPER — Real Ghana Lottery Results from Multiple Sources
# ══════════════════════════════════════════════════════════════════

def fetch_ghanaweb():
    """Scrape GhanaWeb lottery results page."""
    url = "https://www.ghanaweb.com/GhanaHomePage/lottery/"
    results = []
    
    try:
        html = fetch_page(url)
        if not html:
            return results
        
        soup = BeautifulSoup(html, 'lxml')
        
        tables = soup.find_all('table')
        for table in tables:
            rows = table.find_all('tr')
            for row in rows[1:]:
                cells = row.find_all(['td', 'th'])
                if len(cells) >= 3:
                    text = ' '.join(cell.get_text(strip=True) for cell in cells)
                    
                    date_match = re.search(r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})', text)
                    if not date_match:
                        date_match = re.search(r'(\d{4}-\d{2}-\d{2})', text)
                    
                    if date_match:
                        numbers = re.findall(r'\b(\d{1,2})\b', text)
                        numbers = [int(n) for n in numbers if 1 <= int(n) <= 90]
                        
                        if len(numbers) >= 5:
                            date_str = normalize_date(date_match.group(1))
                            results.append({
                                'date': date_str,
                                'time': '16:00',
                                'name': guess_draw_name(text, date_str),
                                'numbers': numbers[:5],
                                'bonus': numbers[5] if len(numbers) > 5 else None,
                                'source': 'GhanaWeb'
                            })
        
        result_divs = soup.find_all(class_=re.compile(r'result|lotto|draw', re.I))
        for div in result_divs:
            text = div.get_text(separator=' ', strip=True)
            date_match = re.search(r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})', text)
            
            if date_match:
                numbers = re.findall(r'\b(\d{1,2})\b', text)
                numbers = [int(n) for n in numbers if 1 <= int(n) <= 90]
                
                if len(numbers) >= 5:
                    date_str = normalize_date(date_match.group(1))
                    results.append({
                        'date': date_str,
                        'time': '16:00',
                        'name': guess_draw_name(text, date_str),
                        'numbers': numbers[:5],
                        'bonus': numbers[5] if len(numbers) > 5 else None,
                        'source': 'GhanaWeb-div'
                    })
        
        print(f"[GhanaWeb] Found {len(results)} results")
        
    except Exception as e:
        print(f"[GhanaWeb] Error: {e}")
    
    return results


def fetch_nlaghana():
    """Scrape NLA Ghana results."""
    url = "https://nlaghana.com/results"
    results = []
    
    try:
        html = fetch_page(url)
        if not html:
            return results
        
        soup = BeautifulSoup(html, 'lxml')
        
        for selector in ['table', '.result-card', '.draw-result', '[class*="result"]']:
            elements = soup.select(selector)
            for elem in elements:
                text = elem.get_text(separator=' ', strip=True)
                
                date_match = re.search(r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})', text)
                if not date_match:
                    date_match = re.search(r'(\d{4}-\d{2}-\d{2})', text)
                
                if date_match:
                    numbers = re.findall(r'\b(\d{1,2})\b', text)
                    numbers = [int(n) for n in numbers if 1 <= int(n) <= 90]
                    
                    if len(numbers) >= 5:
                        date_str = normalize_date(date_match.group(1))
                        results.append({
                            'date': date_str,
                            'time': '16:00',
                            'name': 'NLA General',
                            'numbers': numbers[:5],
                            'bonus': numbers[5] if len(numbers) > 5 else None,
                            'source': 'NLA Ghana'
                        })
        
        print(f"[NLA] Found {len(results)} results")
        
    except Exception as e:
        print(f"[NLA] Error: {e}")
    
    return results


def fetch_lottoresults_ga():
    """Scrape Ghana results from lottoresults.co.za."""
    url = "https://www.lottoresults.co.za/ghana"
    results = []
    
    try:
        html = fetch_page(url)
        if not html:
            return results
        
        soup = BeautifulSoup(html, 'lxml')
        
        tables = soup.find_all('table')
        for table in tables:
            rows = table.find_all('tr')
            for row in rows:
                text = row.get_text(separator=' ', strip=True)
                
                date_match = re.search(r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})', text)
                if date_match:
                    numbers = re.findall(r'\b(\d{1,2})\b', text)
                    numbers = [int(n) for n in numbers if 1 <= int(n) <= 90]
                    
                    if len(numbers) >= 5:
                        date_str = normalize_date(date_match.group(1))
                        results.append({
                            'date': date_str,
                            'time': '16:00',
                            'name': guess_draw_name(text, date_str),
                            'numbers': numbers[:5],
                            'bonus': numbers[5] if len(numbers) > 5 else None,
                            'source': 'LottoResults'
                        })
        
        print(f"[LottoResults] Found {len(results)} results")
        
    except Exception as e:
        print(f"[LottoResults] Error: {e}")
    
    return results


def fetch_590mobile(max_pages=1):
    """
    Fetch Ghana NLA results from 590mobile.com.gh API
    Returns list of dicts with date, name, numbers, bonus
    """
    url = 'https://www.590mobile.com.gh/gameplay.php'
    results = []
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Content-Type': 'application/json',
        'X-Requested-With': 'XMLHttpRequest'
    }
    
    try:
        # Fetch first page to get total pages
        response = requests.post(url, json={'action': 'getActiveResults', 'pageNumber': 1, 'pageSize': 60}, headers=headers, timeout=15)
        
        if response.status_code != 200:
            print(f'[590mobile] HTTP {response.status_code}')
            return results
        
        data = response.json()
        
        if 'draws' not in data:
            print('[590mobile] No draws in response')
            return results
        
        total_pages = data.get('pageSize', 1)
        print(f'[590mobile] Total pages: {total_pages}')
        
        # Fetch all pages
        for page in range(1, min(max_pages, total_pages) + 1):
            print(f'[590mobile] Fetching page {page}/{min(max_pages, total_pages)}...')
            
            if page > 1:
                response = requests.post(url, json={'action': 'getActiveResults', 'pageNumber': page, 'pageSize': 60}, headers=headers, timeout=15)
                if response.status_code != 200:
                    break
                data = response.json()
            
            draws = data.get('draws', [])
            
            for draw in draws:
                try:
                    # Parse date (format: '2026-08-02 06:40:21')
                    date_str = draw.get('resultDate', '')
                    if ' ' in date_str:
                        date_part = date_str.split(' ')[0]
                    else:
                        date_part = date_str
                    
                    # Get numbers
                    winning_numbers = draw.get('winningNumbers', {})
                    if isinstance(winning_numbers, dict):
                        numbers_str = winning_numbers.get('original', '')
                    else:
                        numbers_str = str(winning_numbers)
                    
                    # Parse numbers
                    numbers = []
                    for num in numbers_str.split(','):
                        num = num.strip()
                        if num.isdigit():
                            n = int(num)
                            if 1 <= n <= 90:
                                numbers.append(n)
                    
                    if len(numbers) >= 5:
                        draw_type = normalize_draw_name_590(draw.get('drawType', 'General'))
                        
                        results.append({
                            'date': date_part,
                            'time': '16:00',
                            'name': draw_type,
                            'numbers': numbers[:5],
                            'bonus': numbers[5] if len(numbers) > 5 else None,
                            'source': '590mobile.com.gh'
                        })
                except Exception as e:
                    print(f'  Error parsing draw: {e}')
                    continue
        
        print(f'[590mobile] Found {len(results)} total results')
        
    except Exception as e:
        print(f'[590mobile] Error: {e}')
    
    return results


def normalize_draw_name_590(name):
    """Normalize draw names from 590mobile to our standard format."""
    name_lower = name.lower()
    
    if 'lucky tuesday' in name_lower:
        return 'Lucky Tuesday'
    elif 'fortune thursday' in name_lower or 'fortune tuesday' in name_lower:
        return 'Fortune Tuesday'
    elif 'midweek' in name_lower or 'mid week' in name_lower:
        return 'Mid Week'
    elif 'monday special' in name_lower:
        return 'Monday Special'
    elif 'national weekly' in name_lower:
        return 'National Weekly'
    elif 'super jackpot' in name_lower or 'sunday aseda' in name_lower:
        return 'Super Jackpot'
    elif 'friday bonanza' in name_lower:
        return 'Friday Bonanza'
    elif 'thursday bonus' in name_lower or 'thursday noon' in name_lower:
        return 'Thursday Bonus'
    elif 'wednesday noon' in name_lower or 'wednesday weekly' in name_lower:
        return 'Wednesday Weekly'
    elif 'noon rush' in name_lower:
        if 'monday' in name_lower:
            return 'Monday Special'
        elif 'tuesday' in name_lower:
            return 'Lucky Tuesday'
        elif 'wednesday' in name_lower:
            return 'Mid Week'
        elif 'thursday' in name_lower:
            return 'Thursday Bonus'
        elif 'friday' in name_lower:
            return 'Friday Bonanza'
        elif 'saturday' in name_lower:
            return 'National Weekly'
        elif 'sunday' in name_lower:
            return 'Super Jackpot'
    
    return 'General'


def fetch_all_sources():
    """Fetch from all sources and return combined results."""
    all_results = []
    
    print("Fetching from 590mobile.com.gh (PRIMARY SOURCE)...")
    all_results.extend(fetch_590mobile(max_pages=10))
    time.sleep(1)
    
    print("Fetching from GhanaWeb...")
    all_results.extend(fetch_ghanaweb())
    time.sleep(1)
    
    print("Fetching from NLA Ghana...")
    all_results.extend(fetch_nlaghana())
    time.sleep(1)
    
    print("Fetching from LottoResults...")
    all_results.extend(fetch_lottoresults_ga())
    
    # Remove duplicates
    seen = set()
    unique_results = []
    for r in all_results:
        key = (r['date'], tuple(r['numbers']))
        if key not in seen:
            seen.add(key)
            unique_results.append(r)
    
    print(f"\nTotal unique results: {len(unique_results)}")
    return unique_results


if __name__ == '__main__':
    from database import init_db
    init_db()
    print("Generating sample data...")
    count = populate_with_sample_data()
    print(f"Imported {count} sample draws.")
