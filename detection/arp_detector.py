import json
from pathlib import Path


REPORTS_DIR = Path(__file__).resolve().parents[1] / "reports"


def load_report(path):
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def build_baseline(records):
    baseline = {}

    for record in records:
        baseline[record["ip"]] = record["mac"].lower()

    return baseline


def detect_anomalies(records, baseline):
    alerts = []

    for record in records:
        ip = record["ip"]
        mac = record["mac"].lower()
        station = record["station"]

        expected_mac = baseline.get(ip)

        if expected_mac is not None and mac != expected_mac:

            alerts.append({
                "severity": "HIGH",
                "station": station,
                "ip": ip,
                "expected_mac": expected_mac,
                "observed_mac": mac,
                "message": "Unexpected ARP mapping"
            })

    return alerts


def main():

    reports = sorted(REPORTS_DIR.glob("arp_*.json"))

    if not reports:
        print("No ARP reports found.")
        return

    baseline_path = REPORTS_DIR / "arp_baseline.json"

    if not baseline_path.exists():
        print("Trusted ARP baseline not found.")
        return

    baseline = build_baseline(load_report(baseline_path))

    reports = [
        report for report in reports
        if report != baseline_path
    ]

    if not reports:
        print("No observation reports found.")
        return

    records = load_report(reports[-1])

    alerts = detect_anomalies(records, baseline)

    print("\n===== ARP ANOMALY DETECTOR =====")

    for alert in alerts:
        print(json.dumps(alert, indent=4))

    if not alerts:
        print("[OK] No ARP mapping anomalies detected.")

    print(f"\nTotal alerts: {len(alerts)}")


if __name__ == "__main__":
    main()
