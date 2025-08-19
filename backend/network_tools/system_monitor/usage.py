# backend/system_monitor/usage.py

import psutil
import logging
import time

class SystemMonitor:
    """
    Provides real-time system metrics like CPU, RAM, and network usage.
    """
    def __init__(self):
        """
        Initializes the SystemMonitor.
        """
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
        # Store the last network stats to calculate bandwidth
        self.last_net_io = psutil.net_io_counters()
        self.last_check_time = time.time()

    def get_cpu_usage(self) -> float:
        """
        Gets the current system-wide CPU utilization as a percentage.

        Returns:
            float: The CPU usage percentage.
        """
        try:
            # interval=1 samples CPU usage over 1 second for a more stable reading
            return psutil.cpu_percent(interval=1)
        except Exception as e:
            logging.error(f"Could not retrieve CPU usage: {e}", exc_info=True)
            return 0.0

    def get_ram_usage(self) -> float:
        """
        Gets the current system-wide RAM usage as a percentage.

        Returns:
            float: The RAM usage percentage.
        """
        try:
            return psutil.virtual_memory().percent
        except Exception as e:
            logging.error(f"Could not retrieve RAM usage: {e}", exc_info=True)
            return 0.0

    def get_network_stats(self) -> dict:
        """
        Calculates network bandwidth (bytes sent/received per second).

        Returns:
            dict: A dictionary containing bytes_sent_ps, bytes_recv_ps,
                  and total bytes sent/received.
        """
        try:
            current_net_io = psutil.net_io_counters()
            current_time = time.time()

            # Calculate the time elapsed since the last check
            time_delta = current_time - self.last_check_time
            if time_delta == 0: # Avoid division by zero on the first run
                return {
                    "bytes_sent_ps": 0,
                    "bytes_recv_ps": 0,
                    "total_bytes_sent": current_net_io.bytes_sent,
                    "total_bytes_recv": current_net_io.bytes_recv
                }

            # Calculate the difference in bytes sent and received
            bytes_sent_delta = current_net_io.bytes_sent - self.last_net_io.bytes_sent
            bytes_recv_delta = current_net_io.bytes_recv - self.last_net_io.bytes_recv

            # Calculate bytes per second
            bytes_sent_ps = bytes_sent_delta / time_delta
            bytes_recv_ps = bytes_recv_delta / time_delta

            # Update the last known values for the next calculation
            self.last_net_io = current_net_io
            self.last_check_time = current_time

            return {
                "bytes_sent_ps": round(bytes_sent_ps, 2),
                "bytes_recv_ps": round(bytes_recv_ps, 2),
                "total_bytes_sent": current_net_io.bytes_sent,
                "total_bytes_recv": current_net_io.bytes_recv
            }
        except Exception as e:
            logging.error(f"Could not retrieve network stats: {e}", exc_info=True)
            return {
                "bytes_sent_ps": 0,
                "bytes_recv_ps": 0,
                "total_bytes_sent": 0,
                "total_bytes_recv": 0
            }

# --- Example Usage ---
if __name__ == '__main__':
    monitor = SystemMonitor()
    print("Starting system monitor... Press Ctrl+C to stop.")
    try:
        for i in range(5):
            cpu = monitor.get_cpu_usage()
            ram = monitor.get_ram_usage()
            net = monitor.get_network_stats()
            
            print(f"CPU: {cpu}% | RAM: {ram}% | Network Sent: {net['bytes_sent_ps']} B/s | Network Recv: {net['bytes_recv_ps']} B/s")
            # The first network reading will be zero, subsequent ones will show bandwidth
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nMonitor stopped.")
