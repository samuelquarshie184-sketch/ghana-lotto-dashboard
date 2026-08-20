"""
Automated Daily Data Sync
Fetches latest draws from 590mobile.com.gh automatically
Designed for Vercel Cron Jobs or Render Cron
"""

import os
import sys
import json
from datetime import datetime

# Set environment
os.environ['VERCEL'] = '1'

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scraper import fetch_590mobile, import_historical_results
from database import init_db, get_db, get_draw_count


def daily_sync():
    """
    Main sync function - fetches latest draws and imports new ones
    Returns summary of what was synced
    """
    print("=" * 70)
    print(f"  DAILY SYNC - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    
    try:
        # Initialize database
        init_db()
        
        # Get current draw count
        with get_db() as conn:
            before = conn.execute("SELECT COUNT(*) as cnt FROM draws").fetchone()['cnt']
        print(f"\n📊 Current draws: {before}")
        
        # Fetch latest data (last 5 pages = ~300 draws)
        print("\n⏳ Fetching latest draws from 590mobile...")
        results = fetch_590mobile(max_pages=5)
        print(f"✅ Fetched {len(results)} draws")
        
        if not results:
            print("\n⚠️  No data fetched - 590mobile may be down")
            return {
                'success': False,
                'error': 'No data fetched from 590mobile',
                'timestamp': datetime.now().isoformat()
            }
        
        # Import new draws
        imported = import_historical_results(results)
        print(f"✅ Imported {imported} new draws")
        
        # Get new count
        with get_db() as conn:
            after = conn.execute("SELECT COUNT(*) as cnt FROM draws").fetchone()['cnt']
            date_range = conn.execute("SELECT MIN(draw_date) as earliest, MAX(draw_date) as latest FROM draws").fetchone()
        
        summary = {
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'draws_before': before,
            'draws_after': after,
            'new_draws': after - before,
            'fetched': len(results),
            'imported': imported,
            'date_range': {
                'earliest': date_range['earliest'],
                'latest': date_range['latest']
            }
        }
        
        print(f"\n📊 Sync Summary:")
        print(f"  New draws: {summary['new_draws']}")
        print(f"  Total draws: {after}")
        print(f"  Date range: {date_range['earliest']} to {date_range['latest']}")
        
        return summary
        
    except Exception as e:
        print(f"\n❌ Sync failed: {e}")
        return {
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }


# Run sync if executed directly
if __name__ == '__main__':
    result = daily_sync()
    
    # Save sync log
    log_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, 'sync_log.json')
    
    # Append to log
    logs = []
    if os.path.exists(log_file):
        with open(log_file, 'r') as f:
            logs = json.load(f)
    
    logs.append(result)
    
    # Keep only last 100 syncs
    logs = logs[-100:]
    
    with open(log_file, 'w') as f:
        json.dump(logs, f, indent=2)
    
    print(f"\n Sync log saved to {log_file}")
    print("\n" + "=" * 70)
    print("✅ DAILY SYNC COMPLETE")
    print("=" * 70)
