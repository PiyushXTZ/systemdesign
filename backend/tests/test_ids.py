# backend/tests/test_ids.py

import unittest
import time

# Add the parent directory to the path to allow importing network_tools
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from network_tools.ids import IDS

class TestIDS(unittest.TestCase):
    """
    Unit tests for the simple Intrusion Detection System (IDS) class.
    """

    def setUp(self):
        """
        Set up a new IDS instance before each test.
        Use a short time window for faster testing.
        """
        self.ids = IDS(time_window_seconds=2, max_requests_per_window=5)
        self.test_ip = "192.168.1.100"

    def test_no_suspicious_activity(self):
        """
        Test that normal traffic within the threshold does not trigger the IDS.
        """
        for _ in range(5):
            is_suspicious = self.ids.detect_suspicious_activity(self.test_ip)
            self.assertFalse(is_suspicious, "IDS should not be triggered for requests within the limit.")
        
        # Verify no alerts were logged
        self.assertEqual(len(self.ids.get_alerts()), 0)

    def test_suspicious_activity_triggered(self):
        """
        Test that exceeding the request threshold triggers the IDS.
        """
        # 5 requests should be fine
        for _ in range(5):
            self.ids.detect_suspicious_activity(self.test_ip)

        # The 6th request should be flagged as suspicious
        is_suspicious = self.ids.detect_suspicious_activity(self.test_ip)
        self.assertTrue(is_suspicious, "IDS should be triggered when the request limit is exceeded.")

    def test_time_window_cooldown(self):
        """
        Test that the request count resets after the time window has passed.
        """
        # Trigger the IDS
        for _ in range(6):
            self.ids.detect_suspicious_activity(self.test_ip)
        
        self.assertTrue(self.ids.detect_suspicious_activity(self.test_ip))

        # Wait for the time window (2 seconds) + a small buffer to pass
        time.sleep(2.1)

        # The next request should not be suspicious
        is_suspicious_after_wait = self.ids.detect_suspicious_activity(self.test_ip)
        self.assertFalse(is_suspicious_after_wait, "IDS should cool down after the time window passes.")

    def test_request_weighting(self):
        """
        Test that heavy requests (like a port scan) are weighted correctly.
        """
        # A single request with a weight of 6 should immediately trigger the IDS
        is_suspicious = self.ids.detect_suspicious_activity(self.test_ip, request_weight=6)
        self.assertTrue(is_suspicious, "A single heavy request should trigger the IDS.")

    def test_alert_logging(self):
        """
        Test that alerts are correctly logged and retrieved.
        """
        reason = "Test alert: manual trigger"
        self.ids.log_alert(self.test_ip, reason)

        alerts = self.ids.get_alerts()
        self.assertEqual(len(alerts), 1)
        
        last_alert = alerts[0]
        self.assertEqual(last_alert["source_ip"], self.test_ip)
        self.assertEqual(last_alert["reason"], reason)
        self.assertIn("timestamp", last_alert)

if __name__ == '__main__':
    unittest.main()
