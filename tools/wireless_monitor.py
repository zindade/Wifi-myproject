import time


def monitor_stations(net):

    print("\n===== WIRELESS MONITOR =====")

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

        print(f"\nStation: {station.name}")
        print(f"Interface: {interface}")
        print(result)
