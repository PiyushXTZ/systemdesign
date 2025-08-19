# backend/network_tools/traceroute.py

import subprocess
import platform
import re
import logging

class Traceroute:
    """
    A wrapper for the system's traceroute command to map the route to a host.
    """
    def __init__(self, target_host: str):
        """
        Initializes the Traceroute tool.

        Args:
            target_host (str): The hostname or IP address to trace.
        """
        if not target_host:
            raise ValueError("Target host cannot be empty.")
        self.target_host = target_host
        self.hops = []
        self.error = None
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

    def run(self):
        """
        Executes the traceroute command and parses the output.
        Sets the `hops` or `error` attribute.
        """
        system = platform.system().lower()
        if system == "windows":
            # -d: Do not resolve addresses to hostnames (faster)
            # -w 3000: Wait 3 seconds for each reply
            command = ["tracert", "-d", "-w", "3000", self.target_host]
        else:
            # -n: Do not resolve IP addresses to hostnames
            # -w 2: Set the time to wait for a response to 2 seconds
            # -q 1: Set the number of probes per hop to 1
            command = ["traceroute", "-n", "-w", "2", "-q", "1", self.target_host]

        try:
            logging.info(f"Executing command: {' '.join(command)}")
            # Use a longer timeout for traceroute as it can be slow
            result = subprocess.run(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=60
            )

            if result.returncode == 0:
                self._parse_output(result.stdout)
            else:
                error_message = result.stderr.strip() if result.stderr else "Traceroute command failed."
                logging.error(f"Traceroute failed for {self.target_host}: {error_message}")
                self.error = f"Traceroute failed. Host may be unreachable. Details: {error_message}"

        except subprocess.TimeoutExpired:
            logging.warning(f"Traceroute command timed out for {self.target_host}")
            # Even if it times out, we might have partial results
            if not self.hops:
                self.error = "Request timed out. The host is not responding."
        except FileNotFoundError:
            logging.error("Traceroute command not found. Ensure it's in the system's PATH.")
            self.error = "Traceroute command not found. Is it installed and in your system's PATH?"
        except Exception as e:
            logging.error(f"An unexpected error occurred during traceroute: {e}", exc_info=True)
            self.error = f"An unexpected error occurred: {str(e)}"

    def _parse_output(self, output: str):
        """
        Parses the stdout of the traceroute command to extract hops.

        Args:
            output (str): The captured output from the command.
        """
        lines = output.splitlines()
        # Regex to find an IP address v4
        ip_pattern = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")

        for line in lines:
            line = line.strip()
            # Skip header lines or empty lines
            if not line or "traceroute to" in line.lower() or "tracing route to" in line.lower():
                continue

            ip_match = ip_pattern.search(line)
            hop_ip = ip_match.group(0) if ip_match else "*"
            
            # Simple parsing: extract hop number and IP
            parts = line.split()
            if not parts or not parts[0].isdigit():
                continue
            
            hop_num = int(parts[0])
            
            self.hops.append({
                "hop": hop_num,
                "ip": hop_ip,
                "details": line
            })
        
        if not self.hops:
            self.error = "Could not parse any hops from the traceroute output."
            logging.warning(f"No hops parsed for {self.target_host} from output:\n{output}")
        else:
            logging.info(f"Traceroute for {self.target_host} completed with {len(self.hops)} hops.")

# --- Example Usage ---
if __name__ == '__main__':
    # Test with a reliable host
    google_tracer = Traceroute("google.com")
    google_tracer.run()
    if google_tracer.error:
        print(f"Error tracing google.com: {google_tracer.error}")
    else:
        print("Traceroute to google.com:")
        for hop in google_tracer.hops:
            print(f" {hop['hop']}: {hop['ip']}")

    # Test with a non-existent host
    invalid_tracer = Traceroute("nonexistent.domain.xyz")
    invalid_tracer.run()
    if invalid_tracer.error:
        print(f"\nError tracing nonexistent.domain.xyz: {invalid_tracer.error}")
