# backend/network_tools/port_scan.py

import socket
import threading
import logging
from typing import List

class PortScanner:
    """
    A simple TCP port scanner to check for open ports on a target IP.
    """
    def __init__(self, target_ip: str):
        """
        Initializes the PortScanner.

        Args:
            target_ip (str): The target IP address to scan.
        """
        if not target_ip:
            raise ValueError("Target IP cannot be empty.")
        self.target_ip = target_ip
        self.open_ports = []
        # A lock to prevent race conditions when threads add to the open_ports list
        self._lock = threading.Lock()
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

    def _probe_port(self, port: int):
        """
        Tries to connect to a single port to determine if it's open.

        Args:
            port (int): The port number to check.
        """
        try:
            # Create a new socket for IPv4 and TCP
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            # Set a timeout for the connection attempt to avoid long waits
            sock.settimeout(1.0)
            # Attempt to connect
            result = sock.connect_ex((self.target_ip, port))
            
            # If connect_ex returns 0, the port is open
            if result == 0:
                logging.info(f"Port {port} is open on {self.target_ip}")
                # Acquire the lock before modifying the shared list
                with self._lock:
                    self.open_ports.append(port)
            # No need to log closed ports, as it would be too verbose
            
            sock.close()

        except socket.gaierror:
            # This error occurs if the hostname could not be resolved.
            # We handle this at a higher level, but log it here for debugging.
            logging.error(f"Hostname could not be resolved: {self.target_ip}")
        except socket.error as e:
            # Any other socket errors during the connection attempt.
            logging.warning(f"Couldn't connect to port {port} on {self.target_ip}: {e}")

    def scan_ports(self, ports: List[int]):
        """
        Scans a list of ports on the target IP using multithreading.

        Args:
            ports (List[int]): A list of integer port numbers to scan.
        """
        threads = []
        for port in ports:
            # Create a new thread for each port to be scanned
            thread = threading.Thread(target=self._probe_port, args=(port,))
            threads.append(thread)
            thread.start()

        # Wait for all threads to complete their execution
        for thread in threads:
            thread.join()
            
        # Sort the list of open ports for consistent output
        self.open_ports.sort()
        logging.info(f"Port scan complete for {self.target_ip}. Open ports: {self.open_ports}")

# --- Example Usage ---
if __name__ == '__main__':
    # Use localhost for a safe and reliable test
    # Ensure you have a service running on one of these ports (e.g., a web server on 8000)
    target_ip_local = "127.0.0.1"
    common_ports = [22, 80, 443, 3306, 5432, 8000, 8080]

    scanner = PortScanner(target_ip_local)
    print(f"Scanning {target_ip_local} for open ports...")
    scanner.scan_ports(common_ports)

    if scanner.open_ports:
        print(f"Found open ports: {scanner.open_ports}")
    else:
        print("No open ports found in the specified list.")
