#!/usr/bin/env python3
"""
Web Server для Drone Detector
REST API для веб-интерфейса мониторинга

Запуск: python3 web_server.py --port 8080
"""

import argparse
import json
import logging
import threading
import time
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import sys
import os

# Добавляем путь к модулям
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from drone_detector import DroneDetector, DroneDetection, DRONE_FREQUENCIES

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ============================================================================
# REST API HANDLER
# ============================================================================

class DetectorHTTPHandler(BaseHTTPRequestHandler):
    """HTTP обработчик для API детектора"""

    detector: DroneDetector = None

    def log_message(self, format, *args):
        """Кастомное логирование"""
        logger.info(f"{self.client_address[0]} - {format % args}")

    def send_json_response(self, data: dict, status: int = 200):
        """Отправка JSON ответа"""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data, indent=2).encode())

    def send_html_response(self, html: str, status: int = 200):
        """Отправка HTML ответа"""
        self.send_response(status)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))

    def do_GET(self):
        """Обработка GET запросов"""
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        try:
            if path == '/' or path == '/index.html':
                self.serve_dashboard()

            elif path == '/api/status':
                self.api_get_status()

            elif path == '/api/detections':
                self.api_get_detections(query)

            elif path == '/api/stats':
                self.api_get_stats()

            elif path == '/api/frequencies':
                self.api_get_frequencies()

            elif path == '/api/config':
                self.api_get_config()

            else:
                self.send_error(404, "Not Found")

        except Exception as e:
            logger.error(f"Error handling {path}: {e}")
            self.send_json_response({'error': str(e)}, 500)

    def do_POST(self):
        """Обработка POST запросов"""
        parsed = urlparse(self.path)
        path = parsed.path

        # Чтение body
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode() if content_length > 0 else '{}'

        try:
            data = json.loads(body) if body else {}
        except json.JSONDecodeError:
            data = {}

        try:
            if path == '/api/config/frequencies':
                self.api_set_frequencies(data)
            elif path == '/api/start':
                self.api_start_detector()
            elif path == '/api/stop':
                self.api_stop_detector()
            elif path == '/api/export':
                self.api_export_detections(data)
            else:
                self.send_error(404, "Not Found")

        except Exception as e:
            logger.error(f"Error handling POST {path}: {e}")
            self.send_json_response({'error': str(e)}, 500)

    # === API ENDPOINTS ===

    def serve_dashboard(self):
        """Отдача HTML дашборда"""
        html = self.generate_dashboard_html()
        self.send_html_response(html)

    def api_get_status(self):
        """GET /api/status - Статус детектора"""
        status = {
            'running': self.detector.running if self.detector else False,
            'timestamp': datetime.now().isoformat(),
            'simulation_mode': getattr(self.detector, 'simulation_mode', False),
        }
        if self.detector:
            status['statistics'] = self.detector.get_stats()
        self.send_json_response(status)

    def api_get_detections(self, query: dict):
        """GET /api/detections - Список детектирований"""
        limit = int(query.get('limit', [50])[0])
        band = query.get('band', [None])[0]

        if self.detector:
            detections = self.detector.get_recent_detections(limit)
            if band:
                detections = [d for d in detections if band in d.get('frequency_band', '')]
        else:
            detections = []

        self.send_json_response({
            'count': len(detections),
            'detections': detections
        })

    def api_get_stats(self):
        """GET /api/stats - Статистика"""
        if self.detector:
            stats = self.detector.get_stats()
        else:
            stats = {'error': 'Detector not initialized'}
        self.send_json_response(stats)

    def api_get_frequencies(self):
        """GET /api/frequencies - Доступные частоты"""
        frequencies = []
        for key, band in DRONE_FREQUENCIES.items():
            frequencies.append({
                'key': key,
                'name': band.name,
                'center_freq_mhz': band.center_freq / 1e6,
                'bandwidth_mhz': band.bandwidth / 1e6,
                'description': band.description,
                'drone_types': band.drone_types,
                'monitored': key in (self.detector.scan_frequencies if self.detector else [])
            })
        self.send_json_response({'frequencies': frequencies})

    def api_get_config(self):
        """GET /api/config - Текущая конфигурация"""
        config = {
            'scan_interval': self.detector.config.get('scan_interval', 0.5) if self.detector else 0.5,
            'gain': self.detector.config.get('gain', 'auto') if self.detector else 'auto',
            'monitored_bands': list(self.detector.scan_frequencies) if self.detector else [],
        }
        self.send_json_response(config)

    def api_set_frequencies(self, data: dict):
        """POST /api/config/frequencies - Установить частоты"""
        bands = data.get('bands', [])
        if self.detector:
            valid_bands = [b for b in bands if b in DRONE_FREQUENCIES]
            self.detector.scan_frequencies = valid_bands
            self.send_json_response({'status': 'ok', 'monitored_bands': valid_bands})
        else:
            self.send_json_response({'error': 'Detector not initialized'}, 500)

    def api_start_detector(self):
        """POST /api/start - Запуск детектора"""
        if self.detector and not self.detector.running:
            threading.Thread(target=self.detector.start, daemon=True).start()
            self.send_json_response({'status': 'starting'})
        else:
            self.send_json_response({'status': 'already_running'})

    def api_stop_detector(self):
        """POST /api/stop - Остановка детектора"""
        if self.detector and self.detector.running:
            self.detector.stop()
            self.send_json_response({'status': 'stopped'})
        else:
            self.send_json_response({'status': 'not_running'})

    def api_export_detections(self, data: dict):
        """POST /api/export - Экспорт детектирований"""
        filename = data.get('filename', f'detections_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json')
        if self.detector:
            self.detector.export_detections(filename)
            self.send_json_response({'status': 'ok', 'filename': filename})
        else:
            self.send_json_response({'error': 'Detector not initialized'}, 500)

    # === DASHBOARD HTML ===

    def generate_dashboard_html(self) -> str:
        """Генерация HTML дашборда"""
        return '''<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Drone Detector Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            color: #eee;
            min-height: 100vh;
        }
        .container { max-width: 1400px; margin: 0 auto; padding: 20px; }
        
        header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 20px;
            background: rgba(255,255,255,0.05);
            border-radius: 12px;
            margin-bottom: 20px;
        }
        h1 { font-size: 1.8em; display: flex; align-items: center; gap: 10px; }
        .status-badge {
            padding: 6px 16px;
            border-radius: 20px;
            font-size: 0.9em;
            font-weight: 600;
        }
        .status-running { background: #22c55e; color: #000; }
        .status-stopped { background: #ef4444; color: #fff; }
        
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }
        
        .card {
            background: rgba(255,255,255,0.08);
            border-radius: 12px;
            padding: 20px;
            border: 1px solid rgba(255,255,255,0.1);
        }
        .card h2 {
            font-size: 1.1em;
            color: #a0a0a0;
            margin-bottom: 15px;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .stat-value {
            font-size: 2.5em;
            font-weight: 700;
            background: linear-gradient(135deg, #60a5fa, #a78bfa);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .stat-label { color: #888; font-size: 0.9em; }
        
        .detection-list { max-height: 400px; overflow-y: auto; }
        .detection-item {
            padding: 12px;
            background: rgba(255,255,255,0.03);
            border-radius: 8px;
            margin-bottom: 8px;
            border-left: 3px solid #60a5fa;
            transition: background 0.2s;
        }
        .detection-item:hover { background: rgba(255,255,255,0.08); }
        .detection-item .time { color: #888; font-size: 0.85em; }
        .detection-item .drone { font-weight: 600; color: #60a5fa; }
        .detection-item .freq { color: #22c55e; }
        .detection-item .confidence {
            float: right;
            padding: 2px 8px;
            background: rgba(96, 165, 250, 0.2);
            border-radius: 4px;
            font-size: 0.85em;
        }
        
        .frequency-list { display: grid; gap: 8px; }
        .freq-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 10px 12px;
            background: rgba(255,255,255,0.03);
            border-radius: 6px;
        }
        .freq-item.active { border-left: 3px solid #22c55e; }
        .freq-value { font-family: monospace; color: #60a5fa; }
        
        .controls { display: flex; gap: 10px; flex-wrap: wrap; }
        .btn {
            padding: 10px 20px;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 0.95em;
            font-weight: 500;
            transition: all 0.2s;
        }
        .btn-primary { background: #60a5fa; color: #000; }
        .btn-danger { background: #ef4444; color: #fff; }
        .btn-secondary { background: rgba(255,255,255,0.1); color: #fff; }
        .btn:hover { transform: translateY(-2px); opacity: 0.9; }
        
        .alert-banner {
            display: none;
            padding: 15px 20px;
            background: linear-gradient(90deg, #ef4444, #f97316);
            border-radius: 8px;
            margin-bottom: 20px;
            animation: pulse 2s infinite;
        }
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.8; }
        }
        
        .chart-placeholder {
            height: 200px;
            display: flex;
            align-items: center;
            justify-content: center;
            background: rgba(0,0,0,0.2);
            border-radius: 8px;
            color: #666;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🛸 Drone Detector</h1>
            <div>
                <span class="status-badge" id="status-badge">Checking...</span>
            </div>
        </header>
        
        <div class="alert-banner" id="alert-banner">
            ⚠️ <strong>DETECTION ALERT:</strong> <span id="alert-text">Drone signal detected!</span>
        </div>
        
        <div class="grid">
            <div class="card">
                <h2>📊 Statistics</h2>
                <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px;">
                    <div>
                        <div class="stat-value" id="total-detections">0</div>
                        <div class="stat-label">Total Detections</div>
                    </div>
                    <div>
                        <div class="stat-value" id="total-scans">0</div>
                        <div class="stat-label">Scan Cycles</div>
                    </div>
                </div>
            </div>
            
            <div class="card">
                <h2>📡 Monitored Frequencies</h2>
                <div class="frequency-list" id="frequency-list">
                    Loading...
                </div>
            </div>
            
            <div class="card" style="grid-column: span 2;">
                <h2>🎯 Recent Detections</h2>
                <div class="detection-list" id="detection-list">
                    <div style="color: #666; text-align: center; padding: 40px;">
                        No detections yet. Waiting for drone signals...
                    </div>
                </div>
            </div>
            
            <div class="card">
                <h2>⚙️ Controls</h2>
                <div class="controls">
                    <button class="btn btn-primary" onclick="startDetector()">▶ Start</button>
                    <button class="btn btn-danger" onclick="stopDetector()">⏹ Stop</button>
                    <button class="btn btn-secondary" onclick="exportData()">📥 Export</button>
                    <button class="btn btn-secondary" onclick="loadData()">🔄 Refresh</button>
                </div>
            </div>
            
            <div class="card">
                <h2>📈 Signal Strength</h2>
                <div class="chart-placeholder">
                    [Real-time spectrum display would go here]
                </div>
            </div>
        </div>
    </div>
    
    <script>
        const API_BASE = '';
        
        async function fetchAPI(endpoint) {
            try {
                const response = await fetch(API_BASE + endpoint);
                return await response.json();
            } catch (e) {
                console.error('API Error:', e);
                return null;
            }
        }
        
        async function postAPI(endpoint, data = {}) {
            try {
                const response = await fetch(API_BASE + endpoint, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(data)
                });
                return await response.json();
            } catch (e) {
                console.error('API Error:', e);
                return null;
            }
        }
        
        async function loadData() {
            const status = await fetchAPI('/api/status');
            const detections = await fetchAPI('/api/detections?limit=20');
            const frequencies = await fetchAPI('/api/frequencies');
            
            // Update status
            const badge = document.getElementById('status-badge');
            if (status && status.running) {
                badge.textContent = '● RUNNING';
                badge.className = 'status-badge status-running';
            } else {
                badge.textContent = '○ STOPPED';
                badge.className = 'status-badge status-stopped';
            }
            
            // Update statistics
            if (status && status.statistics) {
                document.getElementById('total-detections').textContent = 
                    status.statistics.total_detections || 0;
                document.getElementById('total-scans').textContent = 
                    status.statistics.total_scans || 0;
            }
            
            // Update detections
            if (detections && detections.detections) {
                const list = document.getElementById('detection-list');
                if (detections.detections.length > 0) {
                    list.innerHTML = detections.detections.map(d => `
                        <div class="detection-item">
                            <span class="confidence">${(d.confidence * 100).toFixed(0)}%</span>
                            <div class="drone">${d.drone_type || 'Unknown'}</div>
                            <div>
                                <span class="freq">${d.frequency_mhz.toFixed(3)} MHz</span>
                                <span style="color: #888"> • ${d.frequency_band}</span>
                            </div>
                            <div class="time">${new Date(d.timestamp).toLocaleString()}</div>
                        </div>
                    `).join('');
                    
                    // Show alert for new detection
                    if (detections.detections.length > 0) {
                        const latest = detections.detections[0];
                        showAlert(`${latest.drone_type} detected at ${latest.frequency_mhz.toFixed(2)} MHz`);
                    }
                }
            }
            
            // Update frequencies
            if (frequencies && frequencies.frequencies) {
                const list = document.getElementById('frequency-list');
                list.innerHTML = frequencies.frequencies.map(f => `
                    <div class="freq-item ${f.monitored ? 'active' : ''}">
                        <span>${f.name}</span>
                        <span class="freq-value">${f.center_freq_mhz.toFixed(1)} MHz</span>
                    </div>
                `).join('');
            }
        }
        
        function showAlert(text) {
            const banner = document.getElementById('alert-banner');
            document.getElementById('alert-text').textContent = text;
            banner.style.display = 'block';
            setTimeout(() => banner.style.display = 'none', 5000);
        }
        
        async function startDetector() {
            await postAPI('/api/start');
            setTimeout(loadData, 1000);
        }
        
        async function stopDetector() {
            await postAPI('/api/stop');
            setTimeout(loadData, 500);
        }
        
        async function exportData() {
            const result = await postAPI('/api/export');
            if (result) alert('Data exported to: ' + result.filename);
        }
        
        // Initial load and periodic refresh
        loadData();
        setInterval(loadData, 2000);
    </script>
</body>
</html>'''
