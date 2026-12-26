import unittest

from detection.arp_detector import (
    build_baseline,
    detect_anomalies
)


class TestARPDetector(unittest.TestCase):

    def setUp(self):
        self.baseline = {
            "192.168.10.254": "02:00:00:00:06:00"
        }

    def test_normal_mapping(self):
        records = [{
            "station": "sta1",
            "ip": "192.168.10.254",
            "mac": "02:00:00:00:06:00"
        }]

        alerts = detect_anomalies(records, self.baseline)

        self.assertEqual(len(alerts), 0)

    def test_unexpected_mac(self):
        records = [{
            "station": "sta1",
            "ip": "192.168.10.254",
            "mac": "02:00:00:00:99:00"
        }]

        alerts = detect_anomalies(records, self.baseline)

        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["severity"], "HIGH")

    def test_empty_records(self):
        alerts = detect_anomalies([], self.baseline)

        self.assertEqual(len(alerts), 0)

    def test_build_baseline(self):
        records = [{
            "ip": "192.168.10.254",
            "mac": "02:00:00:00:06:00"
        }]

        baseline = build_baseline(records)

        self.assertEqual(baseline, self.baseline)


if __name__ == "__main__":
    unittest.main()
