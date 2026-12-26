import time
import json
from datetime import datetime, timezone
from pathlib import Path


def parse_wireless_data(result):

    data = {
        "status": "not_connected",
        "ssid": None,
        "bssid": None,
        "frequency": None,
        "signal": None,
        "bitrate": None
    }

    for line in result.splitlines():

        line = line.strip()

        if line.startswith("Connected to "):
            data["status"] = "connected"
            data["bssid"] = line.split()[2]

        elif line.startswith("SSID:"):
            data["ssid"] = line.split(":", 1)[1].strip()

        elif line.startswith("freq:"):
            data["frequency"] = float(
                line.split(":", 1)[1].strip()
            )

        elif line.startswith("signal:"):
            data["signal"] = float(line.split()[1])

        elif line.startswith("tx bitrate:"):
            data["bitrate"] = float(line.split()[2])

    return data


def save_report(stations):

    reports_dir = Path(__file__).resolve().parents[1] / "reports"
    reports_dir.mkdir(exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    filename = reports_dir / f"wireless_{timestamp}.json"

    with filename.open("w", encoding="utf-8") as file:
        json.dump(stations, file, indent=4)

    print(f"\nReport saved: {filename}")


def monitor_stations(net):

    stations = []

    for station in net.stations:

        interface = f"{station.name}-wlan0"
        deadline = time.monotonic() + 15

        while True:

            result = station.cmd(
                f"iw dev {interface} link"
            )

            if result.strip().startswith("Connected to"):
                break

            if time.monotonic() >= deadline:
                break

            time.sleep(1)

        data = parse_wireless_data(result)

        data["station"] = station.name
        data["interface"] = interface
        data["timestamp"] = datetime.now(
            timezone.utc
        ).isoformat()

        stations.append(data)

    print(json.dumps(stations, indent=4))

    save_report(stations)

    return stations 
