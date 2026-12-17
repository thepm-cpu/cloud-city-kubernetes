from flask import Flask, jsonify
import psycopg2
import os
import socket

app = Flask(__name__)

# Database configuration
def get_db_connection():
    conn = psycopg2.connect(
        host=os.getenv('DATABASE_HOST', 'localhost'),
        database=os.getenv('DATABASE_NAME', 'cloud_city_db'),
        user=os.getenv('DATABASE_USER', 'app_user'),
        password=os.getenv('DATABASE_PASSWORD')
    )
    return conn

@app.route('/')
def hello():
    hostname = socket.gethostname()
    return jsonify({
        'message': 'Welcome to Cloud City v2!',
        'hostname': hostname,
        'status': 'healthy'
    })

@app.route('/health')
def health():
    try:
        # Check database connection
        conn = get_db_connection()
        conn.close()
        db_status = 'healthy'
    except Exception as e:
        db_status = f'unhealthy: {str(e)}'
    
    return jsonify({
        'status': 'healthy',
        'database': db_status,
        'timestamp': '2024-01-01T00:00:00Z'
    }), 200

@app.route('/metrics')
def metrics():
    # Simple metrics endpoint for Prometheus
    metrics_data = """
# HELP http_requests_total Total HTTP requests
# TYPE http_requests_total counter
http_requests_total{{method="GET",endpoint="/"}} 10
http_requests_total{{method="GET",endpoint="/health"}} 5
# HELP app_health Application health status
# TYPE app_health gauge
app_health 1
"""
    return metrics_data, 200, {'Content-Type': 'text/plain'}
@app.route('/visits')
def visits():
    pod = socket.gethostname()
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('CREATE TABLE IF NOT EXISTS visits (id SERIAL PRIMARY KEY, pod TEXT)')
    cur.execute('INSERT INTO visits (pod) VALUES (%s)', (pod,))
    cur.execute('SELECT COUNT(*) FROM visits')
    total = cur.fetchone()[0]
    conn.commit()
    conn.close()
    return jsonify({'total_visits': total, 'served_by': pod})
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)