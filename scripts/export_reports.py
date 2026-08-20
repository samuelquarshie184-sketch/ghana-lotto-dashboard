"""
Export Reports Module
Generate CSV and PDF reports of predictions, accuracy, and draws
"""

import os
import sys
import csv
import json
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import get_db


def export_draws_csv(filepath, draw_type=None, limit=500):
    """Export draw results to CSV"""
    with get_db() as conn:
        query = "SELECT * FROM draws WHERE 1=1"
        params = []
        
        if draw_type:
            query += " AND draw_name = ?"
            params.append(draw_type)
        
        query += " ORDER BY draw_date DESC LIMIT ?"
        params.append(limit)
        
        draws = conn.execute(query, params).fetchall()
    
    with open(filepath, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Date', 'Time', 'Draw Name', 'Numbers', 'Bonus', 'Machine'])
        
        for draw in draws:
            writer.writerow([
                draw['draw_date'],
                draw['draw_time'],
                draw['draw_name'],
                draw['numbers'],
                draw['bonus_number'] if 'bonus_number' in draw.keys() else '',
                draw['draw_machine'] if 'draw_machine' in draw.keys() else ''
            ])
    
    return len(draws)


def export_predictions_csv(filepath, status=None, method=None):
    """Export prediction records to CSV"""
    with get_db() as conn:
        query = "SELECT * FROM prediction_records WHERE 1=1"
        params = []
        
        if status:
            query += " AND status = ?"
            params.append(status)
        
        if method:
            query += " AND method = ?"
            params.append(method)
        
        query += " ORDER BY created_at DESC"
        
        predictions = conn.execute(query, params).fetchall()
    
    with open(filepath, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            'Created', 'Draw Date', 'Draw Name', 'Method',
            'Predicted Numbers', 'Actual Numbers', 'Bonus Predicted',
            'Bonus Actual', 'Status', 'Matches', 'Checked At'
        ])
        
        for pred in predictions:
            keys = pred.keys()
            writer.writerow([
                pred['created_at'],
                pred['draw_date'],
                pred['draw_name'],
                pred['method'],
                pred['predicted_numbers'],
                pred['actual_numbers'] if 'actual_numbers' in keys else '',
                pred['bonus_predicted'] if 'bonus_predicted' in keys else '',
                pred['bonus_actual'] if 'bonus_actual' in keys else '',
                pred['status'],
                pred['matches'],
                pred['checked_at'] if 'checked_at' in keys else ''
            ])
    
    return len(predictions)


def export_accuracy_report_csv(filepath):
    """Export accuracy analysis to CSV"""
    with get_db() as conn:
        # Get overall stats
        total = conn.execute("SELECT COUNT(*) as cnt FROM prediction_records WHERE status != 'pending'").fetchone()['cnt']
        hits = conn.execute("SELECT COUNT(*) as cnt FROM prediction_records WHERE status = 'hit'").fetchone()['cnt']
        partial = conn.execute("SELECT COUNT(*) as cnt FROM prediction_records WHERE status = 'partial'").fetchone()['cnt']
        misses = conn.execute("SELECT COUNT(*) as cnt FROM prediction_records WHERE status = 'miss'").fetchone()['cnt']
        
        # Get stats by method
        methods = conn.execute("""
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
    
    with open(filepath, 'w', newline='') as f:
        writer = csv.writer(f)
        
        # Summary section
        writer.writerow(['ACCURACY REPORT'])
        writer.writerow(['Generated', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
        writer.writerow([])
        writer.writerow(['OVERALL STATS'])
        writer.writerow(['Total Checked', total])
        writer.writerow(['Hits (2+ matches)', hits])
        writer.writerow(['Partial (1 match)', partial])
        writer.writerow(['Misses (0 matches)', misses])
        writer.writerow(['Overall Hit Rate', f"{round(hits/total*100, 1) if total > 0 else 0}%"])
        writer.writerow([])
        writer.writerow(['BY METHOD'])
        writer.writerow(['Method', 'Total', 'Hits', 'Partial', 'Misses', 'Hit Rate %', 'Avg Matches'])
        
        for method in methods:
            writer.writerow([
                method['method'],
                method['total'],
                method['hits'],
                method['partial'],
                method['misses'],
                method['hit_rate'],
                method['avg_matches']
            ])
    
    return len(methods)


def export_sync_log_csv(filepath):
    """Export sync log to CSV"""
    log_file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'sync_log.json')
    
    if not os.path.exists(log_file):
        return 0
    
    with open(log_file, 'r') as f:
        logs = json.load(f)
    
    with open(filepath, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['Timestamp', 'Success', 'Draws Before', 'Draws After', 'New Draws', 'Fetched', 'Imported'])
        
        for log in logs:
            writer.writerow([
                log.get('timestamp', ''),
                log.get('success', False),
                log.get('draws_before', 0),
                log.get('draws_after', 0),
                log.get('new_draws', 0),
                log.get('fetched', 0),
                log.get('imported', 0)
            ])
    
    return len(logs)


if __name__ == '__main__':
    print("=" * 70)
    print("  EXPORT REPORTS TEST")
    print("=" * 70)
    
    export_dir = '/tmp/ghana_lotto_exports'
    os.makedirs(export_dir, exist_ok=True)
    
    print(f"\nExporting to {export_dir}...")
    
    # Export draws
    count = export_draws_csv(f'{export_dir}/draws.csv')
    print(f"✅ Exported {count} draws")
    
    # Export predictions
    count = export_predictions_csv(f'{export_dir}/predictions.csv')
    print(f"✅ Exported {count} predictions")
    
    # Export accuracy
    count = export_accuracy_report_csv(f'{export_dir}/accuracy.csv')
    print(f"✅ Exported accuracy report ({count} methods)")
    
    # Export sync log
    count = export_sync_log_csv(f'{export_dir}/sync_log.csv')
    print(f"✅ Exported {count} sync entries")
    
    print("\n" + "=" * 70)
    print("✅ ALL EXPORTS COMPLETE")
    print("=" * 70)
