from flask import Flask, render_template, jsonify, Response
from database import get_recent_logs, get_stats
import logging
import csv
from io import StringIO

log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/data')
def get_data():
    logs = get_recent_logs()
    stats = get_stats()
    return jsonify({
        'logs': logs,
        'stats': stats
    })

@app.route('/api/download_report')
def download_report():
    logs = get_recent_logs(limit=2000)
    
    si = StringIO()
    cw = csv.writer(si)
    cw.writerow(['ID', 'Timestamp', 'Application Name', 'Device', 'PID', 'Status', 'Suspicious', 'Duration (secs)'])
    
    for log in logs:
        cw.writerow([
            log['id'],
            log['timestamp'],
            log['app_name'],
            log['device'],
            log['pid'],
            log['status'],
            'Yes' if log['suspicious'] else 'No',
            log['duration_secs']
        ])
        
    output = si.getvalue()
    return Response(
        output,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=activity_report.csv"}
    )

def run_server():
    app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)

if __name__ == '__main__':
    run_server()
