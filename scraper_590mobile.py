"""
Scraper for 590mobile.com.gh - Real Ghana NLA Lottery Results 2026
URL: https://www.590mobile.com.gh/results
"""

import requests
from bs4 import BeautifulSoup
import re
from datetime import datetime
import time


def scrape_590mobile(max_pages=10):
    """
    Scrape Ghana NLA results from 590mobile.com.gh
    Returns list of dicts with date, name, numbers, bonus
    """
    url = "https://www.590mobile.com.gh/results"
    results = []
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
    }
    
    for page in range(1, max_pages + 1):
        try:
            # Try different URL patterns for pagination
            if page == 1:
                page_url = url
            else:
                page_url = f"{url}?page={page}"
            
            print(f"Fetching page {page}: {page_url}")
            response = requests.get(page_url, headers=headers, timeout=15)
            
            if response.status_code != 200:
                print(f"  HTTP {response.status_code} - stopping")
                break
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find the results table
            table = soup.find('table')
            if not table:
                print(f"  No table found on page {page}")
                break
            
            rows = table.find_all('tr')
            
            # Skip header row
            for row in rows[1:]:
                cells = row.find_all(['td', 'th'])
                if len(cells) >= 4:
                    # Extract data
                    draw_id = cells[0].get_text(strip=True)
                    draw_name = cells[1].get_text(strip=True)
                    date_str = cells[2].get_text(strip=True)
                    numbers_str = cells[3].get_text(strip=True)
                    
                    # Parse date
                    try:
                        date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                        normalized_date = date_obj.strftime('%Y-%m-%d')
                    except:
                        continue
                    
                    # Parse numbers (comma-separated)
                    numbers = []
                    for num in numbers_str.split(','):
                        num = num.strip()
                        if num.isdigit():
                            n = int(num)
                            if 1 <= n <= 90:
                                numbers.append(n)
                    
                    if len(numbers) >= 5:
                        # Determine draw type
                        draw_type = normalize_draw_name(draw_name)
                        
                        results.append({
                            'date': normalized_date,
                            'time': get_draw_time(draw_name),
                            'name': draw_type,
                            'numbers': numbers[:5],
                            'bonus': numbers[5] if len(numbers) > 5 else None,
                            'source': '590mobile.com.gh'
                        })
            
            print(f"  Found {len([r for r in results if r['date'] == normalized_date])} results on page {page}")
            time.sleep(1)  # Be polite
            
        except Exception as e:
            print(f"  Error on page {page}: {e}")
            break
    
    # Remove duplicates
    seen = set()
    unique = []
    for r in results:
        key = (r['date'], tuple(r['numbers']))
        if key not in seen:
            seen.add(key)
            unique.append(r)
    
    print(f"\nTotal unique results from 590mobile: {len(unique)}")
    return unique


def normalize_draw_name(name):
    """Normalize draw names to our standard format."""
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
        # Noon Rush draws are extra draws, map to General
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


def get_draw_time(draw_name):
    """Get draw time based on draw name."""
    name_lower = draw_name.lower()
    
    if 'noon rush' in name_lower:
        return '12:00'  # Noon draws
    elif 'monday special' in name_lower or 'fortune' in name_lower or 'thursday bonus' in name_lower or 'friday bonanza' in name_lower or 'super jackpot' in name_lower:
        return '19:00'  # Evening draws
    else:
        return '16:00'  # Afternoon draws


if __name__ == '__main__':
    print("=" * 60)
    print("590MOBILE.COM.GH SCRAPER")
    print("=" * 60)
    print()
    
    results = scrape_590mobile(max_pages=5)
    
    if results:
        print(f"\n✅ Found {len(results)} results!")
        print("\nLatest results:")
        for r in sorted(results, key=lambda x: x['date'], reverse=True)[:10]:
            nums = ', '.join(str(n) for n in r['numbers'])
            print(f"  {r['date']} | {r['name']:20s} | {nums}")
    else:
        print("\n❌ No results found.")
