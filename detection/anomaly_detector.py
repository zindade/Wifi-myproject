import json
from pathlib import Path


BASELINE = {
    "sta1": {
        "ssid": "Lab-A",
        "bssid": "02:00:00:00:04:00",
        "frequency": 2412.0
    },
    "sta2": {
        "ssid": "Lab-A",
        "bssid": "02:00:00:00:04:00",
        "frequency": 2412.0
    },
    "sta3": {
        "ssid": "Lab-B",
        "bssid": "02:00:00:00:05:00",
        "frequency": 2462.0
    },
    "sta4": {
        "ssid": "Lab-B",
        "bssid": "02:00:00:00:05:00",
        "frequency": 2462.0
    }
}


def detect_anomalies(stations):

    alerts = []

    for station in stations:

        name = station["station"]

        if name not in BASELINE:
            alerts.append(
                f"[HIGH] Unknown station: {name}"
            )
            continue

        expected = BASELINE[name]

        if station["status"] != "connected":
            alerts.append(
                f"[MEDIUM] {name}: Station disconnected"
            )
            continue

        if station["bssid"] != expected["bssid"]:
            alerts.append(
                f"[HIGH] {name}: Unexpected BSSID"
            )

        if station["ssid"] != expected["ssid"]:
            alerts.append(
                f"[MEDIUM] {name}: Unexpected SSID"
            )

        if station["frequency"] != expected["frequency"]:
            alerts.append(
                f"[MEDIUM] {name}: Unexpected frequency"
            )

        signal = station.get("signal")

        if signal is not None and signal < -75:
            alerts.append(
                f"[LOW] {name}: Weak wireless signal"
            )

    return alerts


def main():

    reports_dir = Path(__file__).resolve().parents[1] / "reports"

    reports = sorted(
        reports_dir.glob("wireless_*.json")
    )

    if not reports:
        print("No wireless reports found.")
        return

    latest_report = reports[-1]

    with latest_report.open(encoding="utf-8") as file:
        stations = json.load(file)

    alerts = detect_anomalies(stations)

    print("\n===== WIRELESS ANOMALY DETECTOR =====")
    print(f"Report: {latest_report.name}")

    if alerts:
        for alert in alerts:
            print(alert)
    else:
        print("[OK] No anomalies detected.")

    print(f"\nTotal alerts: {len(alerts)}")


if __name__ == "__main__":
    main()
