from mn_wifi.net import Mininet_wifi
from mn_wifi.cli import CLI
from mininet.log import setLogLevel


def topology():

    net = Mininet_wifi()

    try:
        # Create stations
        sta1 = net.addStation("sta1", ip="192.168.10.1/24")
        sta2 = net.addStation("sta2", ip="192.168.10.2/24")

        # Create access point
        ap1 = net.addAccessPoint(
            "ap1",
            ssid="Daniel-Lab",
            mode="g",
            channel="6"
        )

        # Create controller
        c0 = net.addController("c0")

        # Configure network
        net.configureNodes()

        # Connect stations
        net.addLink(sta1, ap1)
        net.addLink(sta2, ap1)

        # Start network
        net.build()
        c0.start()
        ap1.start([c0])

        # Interactive terminal
        CLI(net)

    finally:
        net.stop()


if __name__ == "__main__":
    setLogLevel("info")
    topology()
