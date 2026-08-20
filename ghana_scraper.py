"""
Real Ghana Lottery Results Scraper
Fetches actual draw results from public sources:
- GhanaWeb Lottery
- NLA Ghana
- LottoResults.co.za (Ghana section)
- MyLotto24 Ghana
"""

import requests
from bs4 import BeautifulSoup
import re
from datetime import datetime, timedelta
import json
import time


# Draw type mappings for Ghana NLA
DRAW_NAMES = {
    'Monday': ['Monday Special', 'Mon Special'],
    'Tuesday': ['Lucky Tuesday', 'Fortune Tuesday', 'Tue'],
    'Wednesday': ['Mid Week', 'Wed Weekly', 'Wednesday'],
    'Thursday': ['Thursday Bonus', 'Thu Bonus'],
    'Friday': ['Friday Bonanza', 'Fri Bonanza'],
    'Saturday': ['National Weekly', 'Sat National'],
    'Sunday': ['Super Jackpot', 'Sun Jackpot'],
}


def fetch_ghanaweb():
    """
    Scrape GhanaWeb lottery results page.
    URL: https://www.ghanaweb.com/GhanaHomePage/lottery/
    """
    url = "https://www.ghanaweb.com/GhanaHomePage/lottery/"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    results = []
    
    try:
        response = requests.get(url, headers=headers, timeout=15)
        if response.status_code != 200:
            print(f"[GhanaWeb] HTTP {response.status_code}")
            return results
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Strategy 1: Look for tables with lottery results
        tables = soup.find_all('table')
        for table in tables:
            rows = table.find_all('tr')
            for row in rows[1:]:  # Skip header
                cells = row.find_all(['td', 'th'])
                if len(cells) >= 3:
                    text = ' '.join(cell.get_text(strip=True) for cell in cells)
                    
                    # Look for date pattern
                    date_match = re.search(r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})', text)
                    if not date_match:
                        date_match = re.search(r'(\d{4}-\d{2}-\d{2})', text)
                    
                    if date_match:
                        # Find numbers in the text
                        numbers = re.findall(r'\b(\d{1,2})\b', text)
                        numbers = [int(n) for n in numbers if 1 <= int(n) <= 90]
                        
                        if len(numbers) >= 5:
                            date_str = normalize_date(date_match.group(1))
                            
                            # Determine draw name from context
                            draw_name = guess_draw_name(text, date_str)
                            
                            results.append({
                                'date': date_str,
                                'time': '16:00',
                                'name': draw_name,
                                'numbers': numbers[:5],
                                'bonus': numbers[5] if len(numbers) > 5 else None,
                                'source': 'GhanaWeb'
                            })
        
        # Strategy 2: Look for structured divs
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
    """
    Scrape NLA Ghana results.
    URL: https://nlaghana.com/results
    """
    url = "https://nlaghana.com/results"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    results = []
    
    try:
        response = requests.get(url, headers=headers, timeout=15)
        if response.status_code != 200:
            print(f"[NLA] HTTP {response.status_code}")
            return results
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # NLA typically uses tables or card layouts
        # Try multiple selectors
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
    """
    Scrape Ghana results from lottoresults.co.za
    """
    url = "https://www.lottoresults.co.za/ghana"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    results = []
    
    try:
        response = requests.get(url, headers=headers, timeout=15)
        if response.status_code != 200:
            print(f"[LottoResults] HTTP {response.status_code}")
            return results
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Look for result tables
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


def normalize_date(date_str):
    """Normalize various date formats to YYYY-MM-DD."""
    for fmt in ['%Y-%m-%d', '%d/%m/%Y', '%d/%m/%y', '%m/%d/%Y', '%d-%m-%Y']:
        try:
            return datetime.strptime(date_str, fmt).strftime('%Y-%m-%d')
        except ValueError:
            continue
    
    # Try to handle 2-digit year
    for fmt in ['%d/%m/%y']:
        try:
            dt = datetime.strptime(date_str, fmt)
            year = dt.year
            if year < 50:
                year += 2000
            return dt.replace(year=year).strftime('%Y-%m-%d')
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
    
    # Try to infer from date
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


def fetch_all_sources():
    """Fetch from all sources and return combined results."""
    all_results = []
    
    print("Fetching from GhanaWeb...")
    all_results.extend(fetch_ghanaweb())
    time.sleep(1)  # Be polite to servers
    
    print("Fetching from NLA Ghana...")
    all_results.extend(fetch_nlaghana())
    time.sleep(1)
    
    print("Fetching from LottoResults...")
    all_results.extend(fetch_lottoresults_ga())
    
    # Remove duplicates (same date + same numbers)
    seen = set()
    unique_results = []
    for r in all_results:
        key = (r['date'], tuple(r['numbers']))
        if key not in seen:
            seen.add(key)
            unique_results.append(r)
    
    print(f"\nTotal unique results: {len(unique_results)}")
    return unique_results


def get_latest_results(count=10):
    """Get the most recent results from all sources."""
    results = fetch_all_sources()
    
    # Sort by date, newest first
    results.sort(key=lambda x: x['date'], reverse=True)
    
    return results[:count]


if __name__ == '__main__':
    print("=" * 60)
    print("GHANA LOTTERY RESULTS SCRAPER")
    print("=" * 60)
    print()
    
    results = fetch_all_sources()
    
    if results:
        print(f"\n✅ Found {len(results)} results!")
        print("\nLatest results:")
        for r in sorted(results, key=lambda x: x['date'], reverse=True)[:10]:
            nums = ', '.join(str(n) for n in r['numbers'])
            print(f"  {r['date']} | {r['name']:20s} | {nums}")
    else:
        print("\n❌ No results found. Sources may have changed their structure.")
        print("   Try manual entry or check the scraper documentation.")
