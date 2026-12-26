import json
from copy import deepcopy
from pathlib import Path

from detection.anomaly_detector import detect_anomalies


def simulate_incident(stations):

    simulated_data = deepcopy(stations)

    for station in simulated_data:

        if station["station"] == "sta1":

            station["ssid"] = "Lab-A"
            station["bssid"] = "02:00:00:00:99:99"
            station["frequency"] = 2437.0

    return simulated_data


def main():

    project_dir = Path(__file__).resolve().parents[1]
    reports_dir = project_dir / "reports"

    reports = sorted(
        reports_dir.glob("wireless_*.json")
    )

    if not reports:
        print("No wireless reports found.")
        return

    with reports[-1].open(encoding="utf-8") as file:
        original_data = json.load(file)

    simulated_data = simulate_incident(original_data)

    alerts = detect_anomalies(simulated_data)

    print("\n===== SIMULATED SECURITY INCIDENT =====")
    print("Scenario: Unexpected access point association")
    print("Target station: sta1")

    print("\n===== DETECTION RESULTS =====")

    for alert in alerts:
        print(alert)

    print(f"\nTotal alerts: {len(alerts)}")


if __name__ == "__main__":
    main()
