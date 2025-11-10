"""
Flask Web Application for Somalia Dashboard
Live, auto-updating web dashboard
"""

from flask import Flask, render_template, jsonify, send_file
from flask_cors import CORS
import os
import json
from datetime import datetime
import threading
import time

# Import our existing modules
from ona_extractor import ONADataExtractor
from quality_checker import DataQualityChecker
from visualizer import DashboardVisualizer
import config

app = Flask(__name__)
CORS(app)

# Global variables to store latest data
latest_data = {
    'df': None,
    'quality_report': None,
    'last_update': None,
    'update_in_progress': False
}


def update_dashboard_data():
    """Background task to update dashboard data"""
    global latest_data
    
    if latest_data['update_in_progress']:
        return {'status': 'update_already_in_progress'}
    
    latest_data['update_in_progress'] = True
    
    try:
        print(f"🔄 Updating dashboard data at {datetime.now()}")
        
        # Extract data from ONA
        extractor = ONADataExtractor(
            api_token=config.ONA_API_TOKEN,
            base_url=config.ONA_BASE_URL,
            form_id=config.FORM_ID
        )
        
        df = extractor.get_data(use_sample=False)
        
        if df is not None and not df.empty:
            # Run quality checks
            checker = DataQualityChecker(
                df=df,
                min_duration=config.MIN_DURATION_MINUTES,
                max_duration=config.MAX_DURATION_MINUTES
            )
            
            quality_report = checker.run_all_checks()
            
            # Store in global state
            latest_data['df'] = df
            latest_data['quality_report'] = quality_report
            latest_data['last_update'] = datetime.now()
            
            print(f"✅ Dashboard updated successfully: {len(df)} records")
            return {'status': 'success', 'records': len(df)}
        else:
            print("❌ No data retrieved")
            return {'status': 'error', 'message': 'No data retrieved'}
            
    except Exception as e:
        print(f"❌ Error updating dashboard: {str(e)}")
        return {'status': 'error', 'message': str(e)}
    finally:
        latest_data['update_in_progress'] = False


@app.route('/')
def index():
    """Main dashboard page"""
    if latest_data['df'] is None:
        # First time load - update data
        update_dashboard_data()
    
    if latest_data['df'] is not None and latest_data['quality_report'] is not None:
        visualizer = DashboardVisualizer(latest_data['quality_report'], latest_data['df'])
        
        # Create dashboard HTML
        dashboard_html = visualizer.create_full_dashboard()
        
        # Add auto-refresh meta tag
        dashboard_html = dashboard_html.replace(
            '<head>',
            '<head>\n    <meta http-equiv="refresh" content="300">'  # Refresh every 5 minutes
        )
        
        return dashboard_html
    else:
        return """
        <html>
        <head>
            <title>Loading...</title>
            <meta http-equiv="refresh" content="5">
        </head>
        <body style="font-family: Arial; text-align: center; padding: 50px;">
            <h1>🔄 Loading Somalia Dashboard...</h1>
            <p>Fetching data from ONA. This may take a moment.</p>
            <p>Page will refresh automatically.</p>
        </body>
        </html>
        """


@app.route('/api/update')
def api_update():
    """Trigger manual update"""
    result = update_dashboard_data()
    return jsonify(result)


@app.route('/api/status')
def api_status():
    """Get current dashboard status"""
    if latest_data['df'] is not None:
        return jsonify({
            'status': 'active',
            'last_update': latest_data['last_update'].isoformat() if latest_data['last_update'] else None,
            'total_records': len(latest_data['df']),
            'quality_score': DashboardVisualizer(
                latest_data['quality_report'], 
                latest_data['df']
            ).create_summary_cards()['quality_score'],
            'update_in_progress': latest_data['update_in_progress']
        })
    else:
        return jsonify({
            'status': 'initializing',
            'update_in_progress': latest_data['update_in_progress']
        })


@app.route('/api/data/summary')
def api_summary():
    """Get summary statistics as JSON"""
    if latest_data['df'] is not None and latest_data['quality_report'] is not None:
        visualizer = DashboardVisualizer(latest_data['quality_report'], latest_data['df'])
        summary = visualizer.create_summary_cards()
        
        return jsonify({
            'summary': summary,
            'last_update': latest_data['last_update'].isoformat() if latest_data['last_update'] else None
        })
    else:
        return jsonify({'error': 'No data available'}), 404


@app.route('/api/data/districts')
def api_districts():
    """Get district completion data as JSON"""
    if latest_data['quality_report'] is not None:
        completion_data = latest_data['quality_report'].get('completion_by_district')
        if completion_data is not None and not completion_data.empty:
            return jsonify(completion_data.to_dict('records'))
    
    return jsonify({'error': 'No data available'}), 404


@app.route('/api/data/enumerators')
def api_enumerators():
    """Get enumerator performance data as JSON"""
    if latest_data['quality_report'] is not None:
        missing_data = latest_data['quality_report'].get('missing_values', {})
        incomplete_data = latest_data['quality_report'].get('incomplete', {})
        
        return jsonify({
            'missing_values': missing_data,
            'incomplete_submissions': incomplete_data.get('by_enumerator', {}).to_dict() if hasattr(incomplete_data.get('by_enumerator', {}), 'to_dict') else {}
        })
    
    return jsonify({'error': 'No data available'}), 404


def auto_update_loop():
    """Background thread to auto-update dashboard"""
    while True:
        time.sleep(300)  # Update every 5 minutes
        print("⏰ Auto-update triggered")
        update_dashboard_data()


if __name__ == '__main__':
    # Start auto-update thread
    update_thread = threading.Thread(target=auto_update_loop, daemon=True)
    update_thread.start()
    
    print("=" * 60)
    print("🇸🇴 SOMALIA DASHBOARD WEB SERVER")
    print("=" * 60)
    print("\n📊 Dashboard will be available at:")
    print("   http://localhost:5000")
    print("\n🔄 Auto-refresh: Every 5 minutes")
    print("\n📡 API Endpoints:")
    print("   http://localhost:5000/api/status")
    print("   http://localhost:5000/api/update")
    print("   http://localhost:5000/api/data/summary")
    print("   http://localhost:5000/api/data/districts")
    print("   http://localhost:5000/api/data/enumerators")
    print("\n" + "=" * 60)
    print("Press Ctrl+C to stop the server")
    print("=" * 60 + "\n")
    
    # Run Flask app
    app.run(host='0.0.0.0', port=5000, debug=False)
