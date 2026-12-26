from tools.arp_monitor import monitor_arp
from mn_wifi.net import Mininet_wifi
from mn_wifi.cli import CLI
from mininet.log import setLogLevel
from mininet.link import TCLink


def topology():

    net = Mininet_wifi()

    try:
        # Wireless stations
        sta1 = net.addStation(
            "sta1",
            ip="192.168.10.1/24"
        )

        sta3 = net.addStation(
            "sta3",
            ip="192.168.10.3/24"
        )

        # Access point
        ap1 = net.addAccessPoint(
            "ap1",
            ssid="Lab-A",
            mode="g",
            channel="1"
        )

        # Host used as a reference for ARP analysis
        h1 = net.addHost(
            "h1",
            ip="192.168.10.254/24"
        )

        # SDN controller
        c0 = net.addController("c0")

        net.configureNodes()

        net.addLink(sta1, ap1)
        net.addLink(sta3, ap1)
        net.addLink(h1, ap1, cls=TCLink)

        net.build()
        c0.start()
        ap1.start([c0])

        CLI(net)
        monitor_arp(net)

    finally:
        net.stop()


if __name__ == "__main__":
    setLogLevel("info")
    topology()
