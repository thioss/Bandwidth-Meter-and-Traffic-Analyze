# Methodology

## Experimental approach
The project generates UDP measurement traffic between Mininet hosts. The client
transmits datagrams containing a sequence number and timestamp, while the server
records received datagrams and byte counts. Open vSwitch flow statistics provide
network-side packet and byte counters for the matching UDP flow.

## Load variation
The evaluation varies UDP datagram size and target packet rate across five proposed
test cases. Each case should be repeated to assess repeatability. The Mininet topology,
client/server endpoints, UDP port, and counter collection point should remain fixed.

## Data collection
For each run, record the configured datagram size and target rate, actual test duration,
client packet count, server packet count and received bytes, plus OVS packet and byte
counter deltas. OVS deltas are calculated by subtracting the pre-test counter snapshot
from the post-test snapshot.

## Calculations
Application packet loss is calculated from the client sent count and server received
count, provided the server count represents unique packets from that run. Application
throughput uses received application datagram bytes over the measurement duration.
OVS throughput uses the matching flow's byte-counter delta over the same duration.

## Measurement considerations
Application and OVS byte counters may count different protocol layers. The exact OVS
flow match and counter location must be documented. Counter snapshots must bracket
the same traffic interval, and the same packet must not be counted multiple times by
summing ingress and egress rules.
