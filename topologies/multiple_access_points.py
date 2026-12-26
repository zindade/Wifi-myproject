from mn_wifi.net import Mininet_wifi
from mn_wifi.cli import CLI
from mininet.log import setLogLevel
from mininet.link import TCLink
from tools.wireless_monitor import monitor_stations


def topology():

    net = Mininet_wifi()

    try:
        # Create wireless stations
        sta1 = net.addStation("sta1", ip="192.168.10.1/24")
        sta2 = net.addStation("sta2", ip="192.168.10.2/24")
        sta3 = net.addStation("sta3", ip="192.168.10.3/24")
        sta4 = net.addStation("sta4", ip="192.168.10.4/24")

        # Create access point 1
        ap1 = net.addAccessPoint(
            "ap1",
            ssid="Lab-A",
            mode="g",
            channel="1"
        )

        # Create access point 2
        ap2 = net.addAccessPoint(
            "ap2",
            ssid="Lab-B",
            mode="g",
            channel="11"
        )

        # Create SDN controller
        c0 = net.addController("c0")

        # Configure network interfaces
        net.configureNodes()

        # Associate stations
        net.addLink(sta1, ap1)
        net.addLink(sta2, ap1)
        net.addLink(sta3, ap2)
        net.addLink(sta4, ap2)

        # Connect access points
        net.addLink(ap1, ap2, cls=TCLink)

        # Start network
        net.build()
        c0.start()
        ap1.start([c0])
        ap2.start([c0])

        # Monitor wireless stations
        monitor_stations(net)

        # Start interactive CLI
        CLI(net)

    finally:
        net.stop()


if __name__ == "__main__":
    setLogLevel("info")
    topology()  
