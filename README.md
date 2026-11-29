# Bandwidth-Meter-and-Traffic-Analyze
A Python-based bandwidth metering and traffic analysis tool using Software-Defined Networking (SDN) flow statistics to measure real-time throughput, packet loss, and application performance.

# SDN UDP Bandwidth Meter & Dynamic Traffic Analyzer

A Mininet + OpenFlow 1.3 + Ryu SDN project that measures application-layer UDP throughput and packet loss across traffic loads, compares application-level metrics against Open vSwitch flow statistics, and dynamically mitigates network congestion when UDP traffic exceeds 25 Mbps.

---

## Architecture

* **Data Plane (`network_topology.py`):** Emulates three hosts (`h1`, `h2`, `h3`) connected through an Open vSwitch instance (`s1`) operating strictly under **OpenFlow 1.3** and connected to a remote SDN controller at `127.0.0.1:6633`.
* **Control Plane (`ryu_controller.py`):** A Ryu SDN application (`DynamicTrafficMonitor`) that installs explicit Layer-2 and UDP port `5001` forwarding rules, polls `OFPFlowStatsRequest` every 1 second to compute real-time throughput, and installs a `priority=100` drop rule (`idle_timeout=5`) whenever traffic exceeds **25.0 Mbps**.
* **Application Layer (`client.py` & `server.py`):** Custom Python UDP traffic generator and receiver that measure sent/received packet counts, byte volume, throughput (Mbps), and packet loss percentage, exporting structured JSON logs to `results/`.

---

## Repository Structure

```text
├── network_topology.py   # Mininet topology configured for OpenFlow 1.3 & RemoteController
├── ryu_controller.py     # Ryu SDN controller with 1s flow polling & 25 Mbps threshold mitigation
├── client.py             # Paced UDP traffic generator with JSON reporting
├── server.py             # UDP receiver measuring throughput and packet loss
├── results/              # JSON output logs for Static Baseline and Dynamic SDN experiments
├── screenshots/          # Terminal captures of Ryu telemetry and OpenFlow 1.3 flow tables
└── README.md             # Project documentation, setup instructions, and experimental comparison
