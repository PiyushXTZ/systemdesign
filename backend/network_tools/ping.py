# backend/network_tools/ping.py

import subprocess
import platform
import re
import logging

class Ping:
    """
    A wrapper for the system's ping command to measure latency.
    """
    def __init__(self, target_ip: str):
        """
        Initializes the Ping tool.

        Args:
            target_ip (str): The IP address or hostname to ping.
        """
        if not target_ip:
            raise ValueError("Target IP cannot be empty.")
        self.target_ip = target_ip
        self.latency_ms = None
        self.error = None
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

    def run(self):
        """
        Executes the ping command and parses the output to find the latency.
        Sets the `latency_ms` or `error` attribute.
        """
        # Determine the command based on the operating system
        system = platform.system().lower()
        if system == "windows":
            # -n 1: Send only one echo request
            command = ["ping", "-n", "1", self.target_ip]
        else:
            # -c 1: Send only one echo request
            command = ["ping", "-c", "1", self.target_ip]

        try:
            logging.info(f"Executing command: {' '.join(command)}")
            # Execute the command, capturing stdout and stderr
            # timeout=5: Wait a maximum of 5 seconds for the command to complete
            result = subprocess.run(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=5
            )

            # Check if the command was successful
            if result.returncode == 0:
                self._parse_output(result.stdout)
            else:
                # Handle common errors like "unknown host"
                error_message = result.stderr.strip() if result.stderr else "Ping command failed with no stderr."
                logging.error(f"Ping failed for {self.target_ip}: {error_message}")
                self.error = f"Ping failed. Host may be unreachable or unknown. Details: {error_message}"

        except subprocess.TimeoutExpired:
            logging.warning(f"Ping command timed out for {self.target_ip}")
            self.error = "Request timed out. The host is not responding."
        except FileNotFoundError:
            logging.error("Ping command not found. Ensure it's in the system's PATH.")
            self.error = "Ping command not found. Is it installed and in your system's PATH?"
        except Exception as e:
            logging.error(f"An unexpected error occurred during ping: {e}", exc_info=True)
            self.error = f"An unexpected error occurred: {str(e)}"

    def _parse_output(self, output: str):
        """
        Parses the stdout of the ping command to extract latency.

        Args:
            output (str): The captured output from the ping command.
        """
        # Regex to find the time/latency value (works for most English locales)
        # Looks for "time=X.XXX ms" or "time<X ms"
        match = re.search(r"time[=<]([\d\.]+)\s*ms", output)

        if match:
            try:
                # Extract the first captured group (the number) and convert to float
                self.latency_ms = float(match.group(1))
                logging.info(f"Successfully pinged {self.target_ip}, latency: {self.latency_ms} ms")
            except (ValueError, IndexError):
                self.error = "Could not parse latency from ping output."
                logging.error(f"Failed to parse latency from output: {output}")
        else:
            self.error = "Could not find latency information in ping output."
            logging.warning(f"No latency match found in output for {self.target_ip}: {output}")

# --- Example Usage ---
if __name__ == '__main__':
    # Test with a reliable host
    google_pinger = Ping("8.8.8.8")
    google_pinger.run()
    if google_pinger.error:
        print(f"Error pinging 8.8.8.8: {google_pinger.error}")
    else:
        print(f"Latency to 8.8.8.8: {google_pinger.latency_ms} ms")

    # Test with a likely unreachable host
    unreachable_pinger = Ping("192.0.2.1") # An address reserved for documentation
    unreachable_pinger.run()
    if unreachable_pinger.error:
        print(f"Error pinging 192.0.2.1: {unreachable_pinger.error}")
    else:
        print(f"Latency to 192.0.2.1: {unreachable_pinger.latency_ms} ms")
