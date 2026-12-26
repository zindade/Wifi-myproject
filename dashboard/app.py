import json
import subprocess
import sys
from pathlib import Path
from flask import Flask, render_template

app = Flask(__name__)

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"


def load_latest_report(pattern):

    files = sorted(
        path for path in REPORTS.glob(pattern)
        if path.name != "arp_baseline.json"
    )

    if not files:
        return [], None

    try:
        records = json.loads(files[-1].read_text())
        return records, files[-1].name

    except (OSError, ValueError):
        return [], None


def run_detector(filename):

    script = ROOT / "detection" / filename

    if not script.exists():
        return "Detector unavailable."

    try:
        result = subprocess.run(
            [sys.executable, str(script)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=10
        )

        return result.stdout or result.stderr

    except subprocess.TimeoutExpired:
        return "Detector timed out."


@app.route("/")
def index():

    stations, wireless_report = load_latest_report(
        "wireless_*.json"
    )

    arp_records, arp_report = load_latest_report(
        "arp_*.json"
    )

    access_points = {}

    for station in stations:

        ssid = station.get("ssid") or "Disconnected"

        access_points.setdefault(ssid, []).append(station)

    wireless_alerts = (
        run_detector("anomaly_detector.py")
        if stations else "No wireless data available."
    )

    baseline = REPORTS / "arp_baseline.json"

    arp_alerts = "ARP data or baseline unavailable."

    if arp_records and baseline.exists():
        try:
            if json.loads(baseline.read_text()):
                arp_alerts = run_detector("arp_detector.py")
        except (OSError, ValueError):
            arp_alerts = "Invalid ARP baseline."

    return render_template(
        "index.html",
        stations=stations,
        access_points=access_points,
        arp_records=arp_records,
        wireless_report=wireless_report,
        arp_report=arp_report,
        wireless_alerts=wireless_alerts,
        arp_alerts=arp_alerts
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
