# UDP Bandwidth Meter – Experimental Test Plan

## 1. Objective
Evaluate how UDP traffic load and datagram size affect measured throughput and packet
loss, and compare application-level measurements with Open vSwitch (OVS) flow
statistics.

## 2. Test environment to record
For every experiment, document:
- Ubuntu version and VM platform (VirtualBox or VMware)
- VM CPU and RAM allocation
- Mininet and Open vSwitch versions
- Mininet topology and host names/IP addresses
- Client host, server host, UDP destination port (default project port: 5000)
- OVS switch and exact flow match used for counters
- Whether counters are measured at ingress or egress
- Any background traffic or resource-intensive applications

## 3. Proposed test matrix
Run each test three times if time permits. Use the same topology and measurement
procedure for all tests.

| Test | UDP datagram size (bytes) | Target rate (packets/s) | Packets | Approx. offered duration |
|---|---:|---:|---:|---:|
| T1 – Low load | 256 | 100 | 1000 | 10 s |
| T2 – Medium load | 512 | 500 | 1000 | 2 s |
| T3 – High load | 1024 | 1000 | 1000 | 1 s |
| T4 – Larger datagrams | 1400 | 500 | 1000 | 2 s |
| T5 – Stress candidate | 1024 | 2000 | 1000 | 0.5 s |

These are starting points, not guaranteed stress levels. A VM may handle every case
without loss. If so, report that honestly. Consider increasing packet count or
duration consistently if the instructor approves.

## 4. Procedure for each run
1. Ensure the topology is running and hosts can reach one another.
2. Start the UDP server on the destination host.
3. Capture the matching OVS flow counters immediately before traffic starts.
4. Run the UDP client with the selected packet count, datagram size, and target rate.
5. Allow in-flight packets to arrive; use a consistent short settling interval.
6. Capture the same OVS flow counters after the run.
7. Stop/reset the server in a controlled way and save its final output.
8. Record client and server outputs plus OVS before/after counters in the CSV.
9. Repeat for the required number of runs.

## 5. Metrics
Application packet loss:
`(app_packets_sent - app_packets_received) / app_packets_sent * 100`

Application throughput in Mbps:
`app_payload_bytes_received * 8 / duration_s / 1,000,000`

OVS throughput in Mbps:
`ovs_bytes_delta * 8 / duration_s / 1,000,000`

Throughput absolute difference:
`abs(ovs_throughput_mbps - app_throughput_mbps)`

Relative difference (%), using OVS as reference:
`absolute_difference / ovs_throughput_mbps * 100`
Only calculate relative difference when OVS throughput is greater than zero.

## 6. Interpretation
Discuss:
- Whether throughput increases with offered load.
- Whether packet loss changes with packet rate or datagram size.
- Whether repeated runs are consistent.
- Why OVS and application byte counts may differ (header inclusion, counter location,
  flow matching, timing boundaries, and measurement interval).
- Whether packet counts agree after accounting for the selected flow location.

## 7. Validity and limitations
- Use unique sequence numbers per run or reset server state between runs.
- Do not combine counters from multiple OVS rules if this double-counts packets.
- Use before/after counter deltas, not lifetime cumulative counters.
- Ensure the OVS flow matches the test UDP source/destination addresses and port.
- The client uses `time.sleep()` for rate control; actual achieved rate may differ from
  the configured target. Record actual duration and, if possible, actual send rate.
- The provided server's simple sequence-gap method is not robust to packet reordering,
  duplicates, or missing final packets. Treat its loss output cautiously until corrected.
- Do not claim the proposed test matrix proves saturation unless measurements show it.

