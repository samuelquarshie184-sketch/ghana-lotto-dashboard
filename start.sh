#!/bin/bash
# Ghana Lotto Analytics Dashboard - Quick Start Script

echo "🎱 Ghana Lotto Historical Analytics Dashboard"
echo "=============================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    exit 1
fi

# Check if dependencies are installed
if ! python3 -c "import flask" 2>/dev/null; then
    echo "📦 Installing dependencies..."
    pip install -r requirements.txt
fi

# Initialize database
echo "🗄️  Initializing database..."
python3 database.py

# Generate sample data if database is empty
python3 -c "
from database import get_draw_count
from scraper import populate_with_sample_data
if get_draw_count() == 0:
    print('📊 Generating sample data...')
    count = populate_with_sample_data()
    print(f'✅ Imported {count} sample draws')
else:
    print(f'✅ Database already has {get_draw_count()} draws')
"

echo ""
echo "🚀 Starting server..."
echo ""
echo "   Dashboard: http://localhost:5000"
echo "   History:   http://localhost:5000/history"
echo "   Lookup:    http://localhost:5000/lookup"
echo "   Pairs:     http://localhost:5000/pairs"
echo "   Live Feed: http://localhost:5000/live"
echo ""
echo "⚠️  Remember: This is for historical analysis only."
echo "   Lotto draws are random and cannot be predicted."
echo ""
echo "Press Ctrl+C to stop the server"
echo "=============================================="
echo ""

python3 app.py
