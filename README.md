# WiFi Security Monitor — Wireless Network Security Lab

A Python-based cybersecurity portfolio project for emulating IEEE 802.11 networks, collecting wireless and ARP telemetry, and detecting configuration anomalies through rule-based analysis. Built on Mininet-WiFi in a dedicated Ubuntu Server virtual machine, with a Flask dashboard for visualizing saved observations.

**Author:** Daniel Silva · **Stack:** Python 3 · Linux · Mininet-WiFi · Open vSwitch · Flask · HTML/CSS · Git

## Dashboard preview

![WiFi Security Monitor showing four wireless stations, SSID groups and wireless telemetry](docs/screenshots/imagemB.png)

*Dashboard overview: four associated stations, two ARP observations and wireless telemetry from the laboratory.*

![Wireless and ARP monitoring tables and two medium severity wireless alerts](docs/screenshots/imagemA.png)

*Security analysis: two unexpected-frequency alerts for sta1 and sta2; two reachable ARP entries for the reference host. The ARP alert panel correctly indicates that a trusted baseline or usable data is unavailable.*

The wireless and ARP reports shown above were collected in separate laboratory runs. The dashboard combines the latest saved report for each category; it is not a real-time capture or a synchronized network snapshot.

## Project highlights

- Emulated wireless topologies with one or two access points, up to four wireless stations and an SDN controller.
- Connectivity validation with ICMP and Linux networking tools.
- Wireless telemetry collection: SSID, BSSID, association status, frequency, signal strength, bitrate and UTC timestamp.
- Passive ARP neighbor-table monitoring inside virtual stations.
- JSON reports and baseline-driven anomaly detection.
- Synthetic security-event testing and an integration test using controlled configuration drift.
- Local Flask dashboard displaying network groups, monitoring tables and detector output.
- Eleven automated unit tests covering the wireless and ARP detection logic.

## Architecture

```text
Host workstation (Ubuntu)
  ├─ SSH client / browser
  └─ VirtualBox: Ubuntu Server 24.04 LTS (wifi-lab)
       ├─ Mininet-WiFi + Open vSwitch + virtual radios
       │     ├─ Wireless topologies
       │     └─ ARP reference-host scenario
       │
       ├─ Wireless monitor        ARP monitor
       │           └──────┬───────────┘
       │              JSON reports
       │           ┌──────┴───────────┐
       ├─ Wireless detector      ARP detector
       │           └──────┬───────────┘
       └─ Flask dashboard (127.0.0.1:5000)
                      ↑
               Local SSH tunnel
```

The normal multi-AP topology uses two SSIDs on the same IPv4 subnet:

```text
                 SDN controller (c0)
                   /                \
                ap1 ---------------- ap2
             Lab-A / ch 1        Lab-B / ch 11
               /     \             /     \
            sta1     sta2        sta3     sta4
```

| Station | IPv4 address | Expected SSID | Expected frequency |
| --- | --- | --- | --- |
| sta1 | 192.168.10.1/24 | Lab-A | 2412 MHz |
| sta2 | 192.168.10.2/24 | Lab-A | 2412 MHz |
| sta3 | 192.168.10.3/24 | Lab-B | 2462 MHz |
| sta4 | 192.168.10.4/24 | Lab-B | 2462 MHz |

The APs are connected by a virtual Ethernet link. Different SSIDs do not imply IP segmentation. A separate ARP scenario connects two virtual stations and a wired reference host (h1, 192.168.10.254/24) to one AP; h1 is not configured as a router.

## Repository structure

```text
Wifi-myproject/
├── topologies/
│   ├── basic_topology.py
│   ├── multiple_access_points.py
│   └── configuration_drift.py
├── scenarios/
│   └── arp_security/
│       └── arp_lab.py
├── tools/
│   ├── __init__.py
│   ├── wireless_monitor.py
│   └── arp_monitor.py
├── detection/
│   ├── anomaly_detector.py
│   └── arp_detector.py
├── simulations/
│   └── rogue_ap_simulation.py
├── tests/
│   ├── test_anomaly_detector.py
│   └── test_arp_detector.py
├── dashboard/
│   ├── app.py
│   ├── templates/index.html
│   └── static/style.css
├── docs/screenshots/
│   ├── imagemA.png
│   └── imagemB.png
├── reports/                 # generated locally; ignored by Git
├── .gitignore
└── README.md
```

## Technology and prerequisites

| Technology | Purpose |
| --- | --- |
| Oracle VirtualBox / Ubuntu Server 24.04 LTS | Dedicated headless laboratory |
| Python 3.12 | Topologies, parsing, detection and tests |
| [Mininet-WiFi](https://github.com/intrig-unicamp/mininet-wifi) | Wireless and SDN network emulation |
| [Mininet](https://mininet.org/) | Virtual network nodes and namespaces |
| [Open vSwitch](https://www.openvswitch.org/) | Virtual switching |
| mac80211_hwsim | Software-emulated Wi-Fi radios |
| Xvfb | Virtual display for headless graphical dependencies |
| OpenSSH | Remote administration and local dashboard forwarding |
| Flask / Jinja / HTML / CSS | Dashboard |
| unittest / Git / GitHub | Automated testing and version control |

No physical wireless adapter is required for these exercises. A suggested VM configuration is 2 vCPUs, 4 GB RAM and a 30 GB disk; adjust for the host's available resources.

## Installation and environment setup

### 1. Configure the VM

Install Ubuntu Server 24.04 LTS in VirtualBox, create a non-root user (the original lab used `daniel`) and choose a hostname such as `wifi-lab`. Use a NAT adapter for installation and updates, not bridged networking. Keep experimental nodes isolated from external networks.

Inside the VM:

```bash
sudo apt update
sudo apt upgrade -y
sudo apt install git openssh-server xvfb xauth python3-tk python3-flask -y
python3 --version
sudo systemctl status ssh.socket
```

Optional: configure a Portuguese keyboard using `sudo dpkg-reconfigure keyboard-configuration`.

### 2. Configure SSH access

In VirtualBox, go to **Network → Adapter 1 → NAT → Port Forwarding** and add a local rule:

| Protocol | Host IP | Host port | Guest port |
| --- | --- | --- | --- |
| TCP | 127.0.0.1 | 2222 | 22 |

From the host, connect using the account created during installation:

```bash
ssh -p 2222 daniel@127.0.0.1
```

Verify the server's identity on first connection. Keeping the host listener on loopback limits direct access from the LAN.

### 3. Configure Git

```bash
git config --global user.name "Your Name"
git config --global user.email "YOUR_GITHUB_NOREPLY_EMAIL"
git config --global init.defaultBranch main
```

For authenticated GitHub pushes, use a dedicated VM SSH key or another authorized authentication method. Refer to [GitHub's SSH setup documentation](https://docs.github.com/en/authentication/connecting-to-github-with-ssh). Upload only the public key and never commit credentials or private keys.

### 4. Install Mininet-WiFi

Keep the upstream emulator separate from the portfolio repository:

```bash
mkdir -p ~/tools ~/projects
cd ~/tools
git clone https://github.com/intrig-unicamp/mininet-wifi.git
cd mininet-wifi
```

Review the upstream installer and take a VM snapshot before running it with administrator privileges. The original lab used the following installation flags with a virtual display:

```bash
sudo xvfb-run -a util/install.sh -Wlnfv
```

The flags request wireless dependencies, Wmediumd, Mininet, OpenFlow and Open vSwitch. Installation behavior may vary with upstream changes; refer to the official installation guide.

Check the emulator using its source-tree entry point:

```bash
cd ~/tools/mininet-wifi
sudo xvfb-run -a env PYTHONPATH="$PWD" python3 bin/mn --wifi
```

Inside the emulator, run `pingall` and then `exit`.

<details>
<summary>Installation troubleshooting from the original lab</summary>

- If `util/install.sh` cannot be found, confirm that you cloned the upstream Mininet-WiFi repository rather than your own project repository.
- The headless Ubuntu Server installation encountered a Matplotlib TkAgg backend error. Xvfb, xauth and Python Tk were installed, and the interrupted installation was recovered using `sudo xvfb-run -a make install` and `sudo xvfb-run -a util/install.sh -fv`.
- The global `mn` command still referenced ordinary Mininet and rejected `--wifi`. Running `python3 bin/mn` from the upstream source tree with an explicit PYTHONPATH resolved the issue in this lab.
- Open vSwitch was verified with `ovs-vsctl --version` and `sudo systemctl status openvswitch-switch`.
- Xvfb supplies a virtual display; it does not display a desktop on the host.

</details>

### 5. Clone this project

```bash
cd ~/projects
git clone https://github.com/zindade/Wifi-myproject.git
cd Wifi-myproject
```

For a private repository or GitHub push access, use the authorized SSH clone URL instead.

## Run the laboratory

Run all commands from the root of this repository inside the VM. Mininet-WiFi needs elevated privileges to create virtual network interfaces; the detectors and dashboard do not.

### Basic topology

```bash
sudo xvfb-run -a env PYTHONPATH="$HOME/tools/mininet-wifi:$PWD" python3 topologies/basic_topology.py
```

This first topology contains two stations and one AP (Daniel-Lab, channel 6). Use `nodes`, `net` and `pingall` in the emulator console, then `exit`.

### Normal multi-AP topology and monitoring

```bash
sudo xvfb-run -a env PYTHONPATH="$HOME/tools/mininet-wifi:$PWD" python3 topologies/multiple_access_points.py
```

In the Mininet-WiFi console:

```text
nodes
pingall
sta1 iw dev sta1-wlan0 link
exit
```

The monitor reads each station's wireless link and writes a timestamped `reports/wireless_*.json` file. Polling with a timeout allows time for stations to associate before collecting telemetry.

Analyze the latest report:

```bash
python3 detection/anomaly_detector.py
```

### ARP monitoring

```bash
sudo xvfb-run -a env PYTHONPATH="$HOME/tools/mininet-wifi:$PWD" python3 scenarios/arp_security/arp_lab.py
```

In the emulator console, communicate with the reference host and inspect normal neighbor entries:

```text
sta1 ping -c 4 h1
sta3 ping -c 4 h1
sta1 ip neigh show
sta3 ip neigh show
exit
```

The monitor collects IPv4 entries with link-layer addresses before the topology is stopped and saves a nonempty report under `reports/arp_*.json`.

The ARP detector requires a verified, nonempty reference report saved locally as `reports/arp_baseline.json`. Establish the expected IP-to-MAC mappings from the known laboratory configuration, not from an unverified observation. Emulated MAC addresses may change between sessions, so maintain a consistent trusted reference when comparing separate observations.

Once a trusted baseline and an independent observation exist, run:

```bash
python3 detection/arp_detector.py
```

The absence of alerts from an empty or incomplete observation is not evidence that the network is secure.

### Launch the dashboard

In the VM:

```bash
python3 dashboard/app.py
```

On the host, open a separate terminal and establish the local forward:

```bash
ssh -p 2222 -L 127.0.0.1:5000:127.0.0.1:5000 daniel@127.0.0.1
```

Keep both processes running and open **http://localhost:5000** in the host browser. Click **Refresh Reports** to load the latest available reports. The Flask development server is intended for local use only; no public hosting or authentication layer is provided.

## Detection rules

| Observation | Severity |
| --- | --- |
| Unknown station in the wireless report | HIGH |
| Unexpected BSSID | HIGH |
| Unexpected SSID | MEDIUM |
| Unexpected frequency | MEDIUM |
| Disconnected station | MEDIUM |
| Signal below -75 dBm | LOW |
| Unexpected MAC for an IP present in the trusted ARP baseline | HIGH |

An alert indicates a deviation from the expected state; it is not proof of malicious activity.

## Security validation scenarios

### Configuration drift — integration test

A separate emulated topology uses channel 6 for Lab-A instead of the normal channel 1, while Lab-B remains on channel 11.

```bash
sudo xvfb-run -a env PYTHONPATH="$HOME/tools/mininet-wifi:$PWD" python3 topologies/configuration_drift.py
```

After exiting the console, run the wireless detector or refresh the dashboard. The report shown in the screenshots contains two MEDIUM alerts: unexpected frequency for sta1 and sta2. This tests the full pipeline using data measured inside the emulator during a controlled configuration change.

### Synthetic unexpected-association event

The script `simulations/rogue_ap_simulation.py` tests the detector with modified copies of saved report data. It does not launch a fraudulent access point or transmit attack traffic. The original report remains unchanged.

To exercise the rules, first collect a normal wireless report and then run:

```bash
python3 -m simulations.rogue_ap_simulation
```

The recorded result was one HIGH unexpected-BSSID alert and one MEDIUM unexpected-frequency alert.

## Test results

```bash
python3 -m unittest discover -s tests -v
```

| Validation | Recorded result |
| --- | --- |
| Normal multi-AP connectivity | 12/12 directional ping checks; 0% packet loss |
| Normal wireless report | 0 alerts |
| Synthetic association deviation | 2 alerts |
| Emulated configuration drift | 2 MEDIUM alerts |
| ARP scenario connectivity | 8/8 ICMP replies; 0% packet loss |
| ARP monitoring | 2 reachable IPv4 neighbor records |
| Wireless detector unit tests | 7/7 passed |
| ARP detector unit tests | 4/4 passed |
| Dashboard | Rendered in the browser with both report categories and wireless alerts |
| ARP alert integration | Pending trusted baseline and independent observation |

**11/11 unit tests passed** when rerun against the repository's detector and test source files during this documentation update. The connectivity and dashboard observations are from the author's VM. A full fresh-install integration test was not performed during the documentation update.

The unit tests cover expected and unexpected associations, unknown stations, disconnected stations, weak signal, ARP baseline construction, normal and unexpected MAC mappings, and empty ARP input. They use local synthetic records and do not require Mininet-WiFi.

## Development journey

| Milestone | Outcome |
| --- | --- |
| Environment setup | Ubuntu Server, VirtualBox, SSH and GitHub |
| First Python topology | One AP and two virtual stations |
| Multi-AP network | Two APs, four stations and successful connectivity tests |
| Wireless telemetry | JSON reports, parser and association polling |
| Detection engine | Explicit per-station wireless baseline and severity rules |
| Security validation | Synthetic event plus configuration-drift integration test |
| ARP visibility | Neighbor-table collection and baseline comparison module |
| Web interface | Local Flask dashboard and documented screenshots |

## Scope and limitations

- Educational defensive lab, not a production WIDS, exploit framework or SIEM.
- Radios and signal readings are emulated; they do not represent physical wireless measurements.
- Wireless data is sampled at topology startup; ARP data is sampled when leaving the ARP console. The dashboard reads saved reports and does not provide live capture or automatic polling.
- The topology visualization groups stations by reported SSID, not by verified physical AP identity.
- Wireless baselines and thresholds are hardcoded. ARP comparison only checks IPs already present in its baseline; unknown or missing entries are not flagged.
- ARP alert integration still requires a trusted local baseline and validation against an independent observation. The screenshots do not demonstrate a detected ARP incident.
- Reports, Python caches, logs and environment files are excluded from Git. Generate your own reports in the laboratory.
- Run only in your own authorized, isolated virtual environment. Review upstream scripts before elevated execution and preserve VM snapshots. No real-world attacks were executed as part of the documented validation.

Potential future work includes configurable baselines, report correlation and continuous defensive monitoring. These are outside the current portfolio milestone.

## Learning resources

- [Mininet-WiFi upstream repository](https://github.com/intrig-unicamp/mininet-wifi)
- [Mininet-WiFi installation documentation](https://mininet-wifi.github.io/get-started/)
- [Mininet-WiFi usage guide](https://mininet-wifi.github.io/usage/)
- [Python topology examples](https://github.com/intrig-unicamp/mininet-wifi/tree/master/examples)
- [mac80211_hwsim documentation](https://wireless.docs.kernel.org/en/latest/en/users/drivers/mac80211_hwsim.html)
- [Flask documentation](https://flask.palletsprojects.com/)
- [Python unittest documentation](https://docs.python.org/3/library/unittest.html)

---

Personal cybersecurity and software development portfolio project by **Daniel Silva**.
