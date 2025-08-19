# backend/tests/test_ping.py

import unittest
from unittest.mock import patch, MagicMock
import subprocess

# Add the parent directory to the path to allow importing network_tools
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from network_tools.ping import Ping

class TestPing(unittest.TestCase):
    """
    Unit tests for the Ping class.
    These tests use mocking to avoid actual network calls.
    """

    @patch('platform.system', return_value='Linux')
    @patch('subprocess.run')
    def test_ping_success_linux(self, mock_subprocess_run, mock_platform_system):
        """
        Test a successful ping on a Linux-like system.
        """
        # Mock the return value of subprocess.run
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "64 bytes from 8.8.8.8: icmp_seq=1 ttl=116 time=12.345 ms"
        mock_result.stderr = ""
        mock_subprocess_run.return_value = mock_result

        # Run the ping
        pinger = Ping("8.8.8.8")
        pinger.run()

        # Assertions
        self.assertIsNone(pinger.error)
        self.assertEqual(pinger.latency_ms, 12.345)
        # Verify that subprocess.run was called with the correct Linux command
        mock_subprocess_run.assert_called_once_with(
            ["ping", "-c", "1", "8.8.8.8"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=5
        )

    @patch('platform.system', return_value='Windows')
    @patch('subprocess.run')
    def test_ping_success_windows(self, mock_subprocess_run, mock_platform_system):
        """
        Test a successful ping on a Windows system.
        """
        # Mock the return value
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "Reply from 8.8.8.8: bytes=32 time=15ms TTL=116"
        mock_result.stderr = ""
        mock_subprocess_run.return_value = mock_result

        pinger = Ping("8.8.8.8")
        pinger.run()

        self.assertIsNone(pinger.error)
        self.assertEqual(pinger.latency_ms, 15.0)
        # Verify the correct Windows command was used
        mock_subprocess_run.assert_called_once_with(
            ["ping", "-n", "1", "8.8.8.8"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=5
        )

    @patch('subprocess.run')
    def test_ping_failure_unknown_host(self, mock_subprocess_run):
        """
        Test a failed ping due to an unknown host.
        """
        # Mock a failure response
        mock_result = MagicMock()
        mock_result.returncode = 1
        mock_result.stdout = ""
        mock_result.stderr = "ping: unknown host no.such.host"
        mock_subprocess_run.return_value = mock_result

        pinger = Ping("no.such.host")
        pinger.run()

        self.assertIsNone(pinger.latency_ms)
        self.assertIsNotNone(pinger.error)
        self.assertIn("Host may be unreachable or unknown", pinger.error)

    @patch('subprocess.run', side_effect=subprocess.TimeoutExpired(cmd="ping", timeout=5))
    def test_ping_timeout(self, mock_subprocess_run):
        """
        Test a ping that times out.
        """
        pinger = Ping("192.0.2.1") # A non-responsive IP
        pinger.run()

        self.assertIsNone(pinger.latency_ms)
        self.assertIsNotNone(pinger.error)
        self.assertEqual(pinger.error, "Request timed out. The host is not responding.")

if __name__ == '__main__':
    unittest.main()
