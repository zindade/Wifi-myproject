import json
from pathlib import Path
from datetime import datetime, timezone
from ipaddress import ip_address


def monitor_arp(net):

    records = []

    for station in net.stations:

        output = station.cmd("ip neigh show")

        print(f"\nStation: {station.name}")
        print(output)

        for line in output.splitlines():

            fields = line.split()

            if not fields or "lladdr" not in fields:
                continue

            try:
                if ip_address(fields[0]).version != 4:
                    continue
            except ValueError:
                continue

            mac_index = fields.index("lladdr") + 1

            if mac_index >= len(fields):
                continue

            record = {
                "station": station.name,
                "ip": fields[0],
                "mac": fields[mac_index],
                "state": fields[-1],
                "timestamp": datetime.now(
                    timezone.utc
                ).isoformat()
            }

            records.append(record)

    if not records:
        print("[WARNING] No ARP entries collected.")
        return records

    reports_dir = Path(__file__).resolve().parents[1] / "reports"
    reports_dir.mkdir(exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    filename = reports_dir / f"arp_{timestamp}.json"

    with filename.open("w", encoding="utf-8") as file:
        json.dump(records, file, indent=4)

    print("\n===== ARP MONITOR =====")
    print(json.dumps(records, indent=4))
    print(f"\nReport saved: {filename}")

    return records
