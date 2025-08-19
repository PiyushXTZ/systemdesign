# backend/app.py

import threading
from flask import Flask, jsonify, request
from flask_cors import CORS
import logging

# Import your custom modules
from network_tools.ping import Ping
from network_tools.traceroute import Traceroute
from network_tools.port_scan import PortScanner
from network_tools.ids import IDS
from network_tools.system_monitor.usage import SystemMonitor

# --- Basic Flask App Setup ---
app = Flask(__name__)
# Enable CORS for all routes, allowing the React frontend to connect
CORS(app)

# --- Logging Configuration ---
# Configure logging to provide useful output for debugging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# --- Initialize System Tools ---
# Create instances of our tools.
# The IDS is a simple in-memory instance for this example.
system_monitor = SystemMonitor()
ids = IDS()

# --- API Endpoints ---

@app.route('/api/ping', methods=['POST'])
def handle_ping():
    """
    Handles ping requests to a target IP address.
    Expects JSON: {"target": "8.8.8.8"}
    """
    target_ip = request.json.get('target')
    if not target_ip:
        return jsonify({"error": "Target IP is required"}), 400

    # IDS Check: Log the request and check for suspicious activity
    if ids.detect_suspicious_activity(request.remote_addr):
        ids.log_alert(request.remote_addr, "High frequency of requests detected (potential scan)")
        return jsonify({"error": "Suspicious activity detected. Request blocked."}), 429

    logging.info(f"Initiating ping for {target_ip}")
    pinger = Ping(target_ip)
    # Run ping in a separate thread to avoid blocking the server
    ping_thread = threading.Thread(target=pinger.run)
    ping_thread.start()
    ping_thread.join(timeout=10) # Wait for up to 10 seconds

    if ping_thread.is_alive():
        return jsonify({"error": "Ping operation timed out"}), 504

    if pinger.error:
        return jsonify({"error": pinger.error}), 500

    return jsonify({"target": target_ip, "latency": pinger.latency_ms})

@app.route('/api/traceroute', methods=['POST'])
def handle_traceroute():
    """
    Handles traceroute requests to a target host.
    Expects JSON: {"target": "google.com"}
    """
    target_host = request.json.get('target')
    if not target_host:
        return jsonify({"error": "Target host is required"}), 400

    # IDS Check
    if ids.detect_suspicious_activity(request.remote_addr):
        ids.log_alert(request.remote_addr, "High frequency of requests detected")
        return jsonify({"error": "Suspicious activity detected. Request blocked."}), 429

    logging.info(f"Initiating traceroute for {target_host}")
    tracer = Traceroute(target_host)
    # Run traceroute in a thread
    trace_thread = threading.Thread(target=tracer.run)
    trace_thread.start()
    trace_thread.join(timeout=60) # Traceroute can be slow, allow 60s

    if trace_thread.is_alive():
        return jsonify({"error": "Traceroute operation timed out"}), 504

    if tracer.error:
        return jsonify({"error": tracer.error}), 500

    return jsonify({"target": target_host, "hops": tracer.hops})

@app.route('/api/port-scan', methods=['POST'])
def handle_port_scan():
    """
    Handles port scanning requests for a target IP.
    Expects JSON: {"target": "127.0.0.1", "ports": [80, 443, 8080]}
    """
    target_ip = request.json.get('target')
    ports_to_scan = request.json.get('ports')
    if not target_ip or not ports_to_scan:
        return jsonify({"error": "Target IP and a list of ports are required"}), 400

    # IDS Check
    if ids.detect_suspicious_activity(request.remote_addr, request_weight=len(ports_to_scan)):
        ids.log_alert(request.remote_addr, f"Aggressive port scan detected on {target_ip}")
        return jsonify({"error": "Suspicious activity detected. Request blocked."}), 429

    logging.info(f"Initiating port scan for {target_ip} on ports {ports_to_scan}")
    scanner = PortScanner(target_ip)
    # Run scan in a thread
    scan_thread = threading.Thread(target=scanner.scan_ports, args=(ports_to_scan,))
    scan_thread.start()
    scan_thread.join(timeout=120) # Allow up to 2 minutes for scanning

    if scan_thread.is_alive():
        return jsonify({"error": "Port scan operation timed out"}), 504

    return jsonify({"target": target_ip, "open_ports": scanner.open_ports})

@app.route('/api/system-stats', methods=['GET'])
def get_system_stats():
    """
    Returns real-time system metrics (CPU, RAM, Network).
    """
    stats = {
        "cpu_percent": system_monitor.get_cpu_usage(),
        "ram_percent": system_monitor.get_ram_usage(),
        "network_stats": system_monitor.get_network_stats()
    }
    return jsonify(stats)

@app.route('/api/ids-alerts', methods=['GET'])
def get_ids_alerts():
    """
    Returns all logged security alerts from the IDS.
    """
    return jsonify({"alerts": ids.get_alerts()})

# --- Main Execution ---
if __name__ == '__main__':
    # Run the Flask app
    # Use debug=False in a production environment
    app.run(host='0.0.0.0', port=5000, debug=True)
