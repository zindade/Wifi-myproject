import unittest

from detection.anomaly_detector import (
    BASELINE,
    detect_anomalies
)


class TestAnomalyDetector(unittest.TestCase):

    def setUp(self):

        self.station = {
            "station": "sta1",
            "status": "connected",
            "ssid": BASELINE["sta1"]["ssid"],
            "bssid": BASELINE["sta1"]["bssid"],
            "frequency": BASELINE["sta1"]["frequency"],
            "signal": -36
        }

    def test_normal_station(self):

        alerts = detect_anomalies([self.station])

        self.assertEqual(len(alerts), 0)

    def test_unexpected_bssid(self):

        self.station["bssid"] = "02:00:00:00:99:99"

        alerts = detect_anomalies([self.station])

        self.assertIn(
            "[HIGH] sta1: Unexpected BSSID",
            alerts
        )

    def test_unknown_station(self):

        self.station["station"] = "unknown-station"

        alerts = detect_anomalies([self.station])

        self.assertIn(
            "[HIGH] Unknown station: unknown-station",
            alerts
        )

    def test_unexpected_ssid(self):

        self.station["ssid"] = "Unknown-Lab"

        alerts = detect_anomalies([self.station])

        self.assertIn(
            "[MEDIUM] sta1: Unexpected SSID",
            alerts
        )

    def test_unexpected_frequency(self):

        self.station["frequency"] = 2462.0

        alerts = detect_anomalies([self.station])

        self.assertIn(
            "[MEDIUM] sta1: Unexpected frequency",
            alerts
        )

    def test_disconnected_station(self):

        self.station["status"] = "not_connected"

        alerts = detect_anomalies([self.station])

        self.assertIn(
            "[MEDIUM] sta1: Station disconnected",
            alerts
        )

    def test_weak_signal(self):

        self.station["signal"] = -85

        alerts = detect_anomalies([self.station])

        self.assertIn(
            "[LOW] sta1: Weak wireless signal",
            alerts
        )


if __name__ == "__main__":
    unittest.main()
