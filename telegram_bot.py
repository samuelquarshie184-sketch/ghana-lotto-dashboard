"""
Ghana Lotto Analytics — Telegram Bot
Get stats, alerts, and analysis directly in Telegram.

Setup:
1. Talk to @BotFather on Telegram
2. Send /newbot and follow instructions
3. Copy the bot token
4. Set environment variable: TELEGRAM_BOT_TOKEN=your_token_here
5. Run: python telegram_bot.py
"""

import os
import json
import requests
from datetime import datetime

# ═══ Configuration ═══
BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN', '')
API_BASE = f'https://api.telegram.org/bot{BOT_TOKEN}'
LOCAL_API = os.environ.get('LOCAL_API_URL', 'http://localhost:5000')

# ═══ Telegram API Helpers ═══

def send_message(chat_id, text, parse_mode='HTML'):
    """Send a message to a Telegram chat."""
    if not BOT_TOKEN:
        print("⚠️ No TELEGRAM_BOT_TOKEN set. Messages won't be sent.")
        return None
    
    url = f'{API_BASE}/sendMessage'
    data = {
        'chat_id': chat_id,
        'text': text,
        'parse_mode': parse_mode
    }
    try:
        resp = requests.post(url, data=data, timeout=10)
        return resp.json()
    except Exception as e:
        print(f"Error sending message: {e}")
        return None


def get_updates(offset=None):
    """Get new updates from Telegram."""
    url = f'{API_BASE}/getUpdates'
    params = {'timeout': 30}
    if offset:
        params['offset'] = offset
    try:
        resp = requests.get(url, params=params, timeout=35)
        return resp.json().get('result', [])
    except Exception as e:
        print(f"Error getting updates: {e}")
        return []


def fetch_api(endpoint):
    """Fetch data from the local Flask API."""
    try:
        resp = requests.get(f'{LOCAL_API}{endpoint}', timeout=10)
        return resp.json()
    except Exception as e:
        return {'error': str(e)}


# ═══ Bot Commands ═══

COMMANDS = {
    '/start': 'Welcome message',
    '/help': 'Show all commands',
    '/hot': 'Hottest numbers',
    '/cold': 'Coldest numbers',
    '/overdue': 'Most overdue numbers',
    '/frequency': 'Number frequency',
    '/gaps': 'Current gaps',
    '/pairs': 'Top pairs',
    '/sum': 'Sum analysis',
    '/oddeven': 'Odd/Even ratios',
    '/streaks': 'Current streaks',
    '/random': 'Generate random numbers',
    '/number <n>': 'History for number n',
    '/summary': 'Dashboard summary',
    '/alert': 'Trigger a pattern scan'
}

DISCLAIMER = "\n\n<i>⚠️ Historical stats only. Draws are random — past results do not predict future outcomes.</i>"


def handle_start(chat_id):
    """Welcome message."""
    text = (
        "🎱 <b>Ghana Lotto Analytics Bot</b>\n\n"
        "Your personal lottery statistics assistant!\n\n"
        "<b>Available Commands:</b>\n"
        "📊 /hot — Hottest numbers\n"
        "❄️ /cold — Coldest numbers\n"
        "⏳ /overdue — Most overdue numbers\n"
        "📈 /frequency — Number frequencies\n"
        "📉 /gaps — Current gaps\n"
        "🔗 /pairs — Top number pairs\n"
        "🔢 /sum — Sum analysis\n"
        "⚖️ /oddeven — Odd/Even ratios\n"
        "🔥 /streaks — Active streaks\n"
        "🎲 /random — Random numbers\n"
        "🔍 /number 7 — Lookup number\n"
        "📋 /summary — Full summary\n"
        "🔔 /alert — Scan for patterns\n"
        "❓ /help — This message\n"
        f"{DISCLAIMER}"
    )
    send_message(chat_id, text)


def handle_hot(chat_id):
    """Show hottest numbers."""
    data = fetch_api('/api/hot-cold?period=30')
    if 'error' in data:
        send_message(chat_id, f"❌ Error: {data['error']}")
        return
    
    text = "🔥 <b>Hottest Numbers</b> (last 30 days)\n\n"
    for item in data.get('hot', [])[:10]:
        bar = '🟠' * min(item['count'], 10)
        text += f"<code>{item['number']:>2}</code> — {item['count']}× {bar}\n"
    
    text += DISCLAIMER
    send_message(chat_id, text)


def handle_cold(chat_id):
    """Show coldest numbers."""
    data = fetch_api('/api/hot-cold?period=30')
    if 'error' in data:
        send_message(chat_id, f"❌ Error: {data['error']}")
        return
    
    text = "❄️ <b>Coldest Numbers</b> (last 30 days)\n\n"
    for item in data.get('cold', [])[:10]:
        bar = '🔵' * min(max(item['count'], 1), 10)
        text += f"<code>{item['number']:>2}</code> — {item['count']}× {bar}\n"
    
    text += DISCLAIMER
    send_message(chat_id, text)


def handle_overdue(chat_id):
    """Show overdue numbers."""
    data = fetch_api('/api/overdue?top=15')
    if 'error' in data:
        send_message(chat_id, f"❌ Error: {data['error']}")
        return
    
    text = "⏳ <b>Most Overdue Numbers</b>\n\n"
    for item in data.get('data', [])[:15]:
        bar = '🔴' * min(item['gap'] // 5, 15)
        text += f"<code>{item['number']:>2}</code> — {item['gap']} draws {bar}\n"
    
    text += DISCLAIMER
    send_message(chat_id, text)


def handle_frequency(chat_id):
    """Show frequency distribution."""
    data = fetch_api('/api/frequency')
    if 'error' in data:
        send_message(chat_id, f"❌ Error: {data['error']}")
        return
    
    items = data.get('data', [])
    text = f"📈 <b>Top 15 by Frequency</b>\n\n"
    for item in items[:15]:
        text += f"<code>{item['number']:>2}</code> — {item['count']}×\n"
    
    text += DISCLAIMER
    send_message(chat_id, text)


def handle_gaps(chat_id):
    """Show current gaps."""
    data = fetch_api('/api/gaps')
    if 'error' in data:
        send_message(chat_id, f"❌ Error: {data['error']}")
        return
    
    items = sorted(data.get('data', []), key=lambda x: x['gap'], reverse=True)
    text = "📉 <b>Top 15 Gaps</b> (draws since last appearance)\n\n"
    for item in items[:15]:
        text += f"<code>{item['number']:>2}</code> — {item['gap']} draws\n"
    
    text += DISCLAIMER
    send_message(chat_id, text)


def handle_pairs(chat_id):
    """Show top pairs."""
    data = fetch_api('/api/pairs?top=10')
    if 'error' in data:
        send_message(chat_id, f"❌ Error: {data['error']}")
        return
    
    text = "🔗 <b>Top Number Pairs</b>\n\n"
    for item in data.get('data', [])[:10]:
        text += f"<code>{item['number1']:>2}</code> + <code>{item['number2']:>2}</code> — {item['count']}× together\n"
    
    text += DISCLAIMER
    send_message(chat_id, text)


def handle_sum(chat_id):
    """Show sum analysis."""
    data = fetch_api('/api/sum-analysis')
    if 'error' in data:
        send_message(chat_id, f"❌ Error: {data['error']}")
        return
    
    text = (
        "🔢 <b>Sum Analysis</b>\n\n"
        f"📊 Average Sum: <b>{data.get('average', 'N/A')}</b>\n"
        f"📉 Minimum: <b>{data.get('min', 'N/A')}</b>\n"
        f"📈 Maximum: <b>{data.get('max', 'N/A')}</b>\n"
        f"📋 Total Draws: <b>{data.get('total_draws', 'N/A')}</b>\n"
        f"{DISCLAIMER}"
    )
    send_message(chat_id, text)


def handle_oddeven(chat_id):
    """Show odd/even analysis."""
    data = fetch_api('/api/odd-even')
    if 'error' in data:
        send_message(chat_id, f"❌ Error: {data['error']}")
        return
    
    text = "⚖️ <b>Odd/Even Ratios</b>\n\n"
    for ratio, count in list(data.get('distribution', {}).items())[:6]:
        pct = round(count / data.get('total_draws', 1) * 100, 1)
        bar = '🟣' * max(1, count // 20)
        text += f"{ratio} — {count}× ({pct}%) {bar}\n"
    
    if data.get('most_common'):
        text += f"\n🏆 Most common: <b>{data['most_common'][0]}</b>\n"
    
    text += DISCLAIMER
    send_message(chat_id, text)


def handle_streaks(chat_id):
    """Show streak analysis."""
    data = fetch_api('/api/streaks')
    if 'error' in data:
        send_message(chat_id, f"❌ Error: {data['error']}")
        return
    
    text = "🔥 <b>Active Streaks</b>\n\n"
    if data.get('active_streaks'):
        for s in data['active_streaks'][:10]:
            text += f"<code>{s['number']:>2}</code> — {s['streak']} draw{'s' if s['streak'] != 1 else ''}\n"
    else:
        text += "No active streaks\n"
    
    text += f"\n🏆 <b>Longest Historical Streaks</b>\n\n"
    for s in data.get('max_streaks', [])[:5]:
        text += f"<code>{s['number']:>2}</code> — {s['streak']} draws\n"
    
    text += DISCLAIMER
    send_message(chat_id, text)


def handle_random(chat_id):
    """Generate random numbers."""
    data = fetch_api('/api/random-numbers?count=5')
    if 'error' in data:
        send_message(chat_id, f"❌ Error: {data['error']}")
        return
    
    nums = data.get('numbers', [])
    balls = ' '.join([f'🎱 {n}' for n in nums])
    
    text = (
        f"🎲 <b>Random Numbers</b>\n\n"
        f"{balls}\n\n"
        f"<i>⚠️ These are RANDOM numbers. They have no higher probability than any other combination.</i>"
    )
    send_message(chat_id, text)


def handle_number(chat_id, number):
    """Show history for a specific number."""
    try:
        num = int(number)
    except (ValueError, TypeError):
        send_message(chat_id, "❌ Please provide a valid number: /number 7")
        return
    
    if num < 1 or num > 90:
        send_message(chat_id, "❌ Number must be between 1 and 90")
        return
    
    data = fetch_api(f'/api/number/{num}')
    if 'error' in data:
        send_message(chat_id, f"❌ Error: {data['error']}")
        return
    
    text = (
        f"🔍 <b>Number {num}</b>\n\n"
        f"📊 Total Appearances: <b>{data.get('total_appearances', 'N/A')}</b>\n"
        f"⏳ Current Gap: <b>{data.get('current_gap', 'N/A')}</b> draws\n"
        f"📋 History Entries: <b>{len(data.get('history', []))}</b>\n"
    )
    
    # Show last 5 appearances
    if data.get('history'):
        text += f"\n<b>Last 5 Appearances:</b>\n"
        for h in data['history'][:5]:
            text += f"  {h['draw_date']} — {h['draw_name']}\n"
    
    text += DISCLAIMER
    send_message(chat_id, text)


def handle_summary(chat_id):
    """Show dashboard summary."""
    data = fetch_api('/api/summary')
    if 'error' in data:
        send_message(chat_id, f"❌ Error: {data['error']}")
        return
    
    summary = data.get('summary', {})
    text = (
        "📋 <b>Dashboard Summary</b>\n\n"
        f"📊 Total Draws: <b>{summary.get('total_draws', 'N/A')}</b>\n"
        f"📅 Date Range: {summary.get('earliest_date', '?')} to {summary.get('latest_date', '?')}\n"
        f"🔢 Unique Numbers: <b>{summary.get('unique_numbers', 'N/A')}</b>\n"
        f"📋 Draw Types: <b>{len(summary.get('draw_types', []))}</b>\n\n"
    )
    
    # Add hot numbers
    hot = data.get('hot_numbers', [])[:5]
    if hot:
        text += "🔥 <b>Top 5 Hot:</b> " + ', '.join([f"{h['number']}({h['count']}×)" for h in hot]) + "\n\n"
    
    # Add overdue
    overdue = data.get('overdue', [])[:5]
    if overdue:
        text += "⏳ <b>Top 5 Overdue:</b> " + ', '.join([f"{o['number']}({o['gap']}d)" for o in overdue]) + "\n"
    
    text += DISCLAIMER
    send_message(chat_id, text)


def handle_alert_scan(chat_id):
    """Run a pattern scan and send results."""
    # Fetch data for pattern scan
    streaks = fetch_api('/api/streaks')
    overdue = fetch_api('/api/overdue?top=10')
    
    text = "🔔 <b>Pattern Scan Results</b>\n\n"
    
    # Check hot streaks
    active = streaks.get('active_streaks', [])
    if active:
        hot = [s for s in active if s['streak'] >= 3]
        if hot:
            text += "🔥 <b>Hot Streaks:</b>\n"
            for s in hot[:5]:
                text += f"  Number {s['number']} — {s['streak']} draws\n"
            text += "\n"
    
    # Check overdue
    overdue_nums = overdue.get('data', [])
    very_overdue = [o for o in overdue_nums if o['gap'] >= 50]
    if very_overdue:
        text += "⏳ <b>Very Overdue (50+ draws):</b>\n"
        for o in very_overdue[:5]:
            text += f"  Number {o['number']} — {o['gap']} draws\n"
        text += "\n"
    
    if not active and not very_overdue:
        text += "✅ No significant patterns detected.\n"
    
    text += f"\n<i>Scanned at {datetime.now().strftime('%H:%M:%S')}</i>"
    text += DISCLAIMER
    send_message(chat_id, text)


# ═══ Command Router ═══

def handle_message(chat_id, text):
    """Route incoming messages to appropriate handlers."""
    text = text.strip()
    
    if text == '/start' or text == '/help':
        handle_start(chat_id)
    elif text == '/hot':
        handle_hot(chat_id)
    elif text == '/cold':
        handle_cold(chat_id)
    elif text == '/overdue':
        handle_overdue(chat_id)
    elif text == '/frequency':
        handle_frequency(chat_id)
    elif text == '/gaps':
        handle_gaps(chat_id)
    elif text == '/pairs':
        handle_pairs(chat_id)
    elif text == '/sum':
        handle_sum(chat_id)
    elif text == '/oddeven':
        handle_oddeven(chat_id)
    elif text == '/streaks':
        handle_streaks(chat_id)
    elif text == '/random':
        handle_random(chat_id)
    elif text.startswith('/number'):
        parts = text.split()
        num = parts[1] if len(parts) > 1 else None
        handle_number(chat_id, num)
    elif text == '/summary':
        handle_summary(chat_id)
    elif text == '/alert':
        handle_alert_scan(chat_id)
    else:
        send_message(chat_id, 
            "❓ Unknown command. Send /help to see available commands."
            f"{DISCLAIMER}"
        )


# ═══ Alert Sender (Can be called from Flask app) ═══

def send_alert_to_subscribers(subscribers, icon, title, message, numbers=None):
    """Send alert to all subscribers."""
    balls = ' '.join([str(n) for n in (numbers or [])])
    text = (
        f"{icon} <b>ALERT: {title}</b>\n\n"
        f"{message}\n"
    )
    if numbers:
        text += f"\n🎱 Numbers: {balls}\n"
    text += DISCLAIMER
    
    for chat_id in subscribers:
        send_message(chat_id, text)


# ═══ Main Bot Loop ═══

def run_bot():
    """Main polling loop for the Telegram bot."""
    if not BOT_TOKEN:
        print("❌ TELEGRAM_BOT_TOKEN not set!")
        print("1. Talk to @BotFather on Telegram")
        print("2. Send /newbot and follow instructions")
        print("3. Set: export TELEGRAM_BOT_TOKEN=your_token_here")
        print("4. Run this script again")
        return
    
    print(f"🤖 Telegram Bot starting...")
    print(f"📡 Local API: {LOCAL_API}")
    
    offset = None
    
    while True:
        try:
            updates = get_updates(offset)
            
            for update in updates:
                offset = update['update_id'] + 1
                
                message = update.get('message', {})
                chat_id = message.get('chat', {}).get('id')
                text = message.get('text', '')
                
                if chat_id and text:
                    print(f"📩 [{chat_id}] {text}")
                    handle_message(chat_id, text)
                    
        except KeyboardInterrupt:
            print("\n🛑 Bot stopped.")
            break
        except Exception as e:
            print(f"Error: {e}")
            import time
            time.sleep(5)


if __name__ == '__main__':
    run_bot()
