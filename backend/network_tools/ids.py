# backend/network_tools/ids.py

import time
import logging
from collections import defaultdict, deque
from threading import Lock

class IDS:
    """
    A simple Intrusion Detection System to monitor and flag suspicious activity.
    This implementation is in-memory and not persistent.
    """
    def __init__(self, time_window_seconds=60, max_requests_per_window=15):
        """
        Initializes the IDS.

        Args:
            time_window_seconds (int): The time frame in seconds to analyze requests.
            max_requests_per_window (int): The number of requests from a single IP
                                           to be considered suspicious.
        """
        # A dictionary to store request timestamps for each IP address.
        # The deque provides efficient appends and pops from both ends.
        self.ip_requests = defaultdict(lambda: deque())
        
        # A list to store alerts that have been triggered.
        self.alerts = []
        
        # Configuration for detection logic
        self.time_window = time_window_seconds
        self.max_requests = max_requests_per_window
        
        # Thread-safe locks for accessing shared data
        self._ip_lock = Lock()
        self._alerts_lock = Lock()
        
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

    def detect_suspicious_activity(self, client_ip: str, request_weight: int = 1) -> bool:
        """
        Records a request from an IP and checks if it exceeds the defined threshold.

        Args:
            client_ip (str): The IP address of the client making the request.
            request_weight (int): The "cost" of the request. A port scan is heavier
                                  than a single ping.

        Returns:
            bool: True if the activity is deemed suspicious, False otherwise.
        """
        current_time = time.time()
        
        with self._ip_lock:
            # Get the request history for this IP
            request_times = self.ip_requests[client_ip]
            
            # Remove timestamps that are older than our time window
            while request_times and request_times[0] <= current_time - self.time_window:
                request_times.popleft()
            
            # Add the current request timestamp(s) based on weight
            for _ in range(request_weight):
                request_times.append(current_time)
            
            # Check if the number of requests in the window exceeds the max
            if len(request_times) > self.max_requests:
                logging.warning(f"Suspicious activity detected from IP: {client_ip}")
                return True
                
        return False

    def log_alert(self, client_ip: str, reason: str):
        """
        Logs a security alert.

        Args:
            client_ip (str): The IP address associated with the alert.
            reason (str): A description of why the alert was triggered.
        """
        alert = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "source_ip": client_ip,
            "reason": reason
        }
        with self._alerts_lock:
            self.alerts.append(alert)
        logging.info(f"Alert logged for {client_ip}: {reason}")

    def get_alerts(self) -> list:
        """
        Retrieves all logged alerts.

        Returns:
            list: A list of alert dictionaries.
        """
        with self._alerts_lock:
            # Return a copy to prevent modification of the original list
            return list(self.alerts)

# --- Example Usage ---
if __name__ == '__main__':
    ids_system = IDS(time_window_seconds=5, max_requests_per_window=5)
    test_ip = "192.168.1.100"

    print(f"Simulating rapid requests from {test_ip}...")
    for i in range(6):
        print(f"Request {i+1}...")
        is_suspicious = ids_system.detect_suspicious_activity(test_ip)
        if is_suspicious:
            print(f"  -> Suspicious activity detected on request {i+1}!")
            ids_system.log_alert(test_ip, "Exceeded request threshold")
            break
        time.sleep(0.2)

    print("\nWaiting for time window to pass...")
    time.sleep(5)

    print(f"Simulating a single, valid request from {test_ip} after cooldown...")
    is_suspicious = ids_system.detect_suspicious_activity(test_ip)
    print(f"  -> Suspicious? {is_suspicious}")

    print("\n--- All Alerts ---")
    print(ids_system.get_alerts())
