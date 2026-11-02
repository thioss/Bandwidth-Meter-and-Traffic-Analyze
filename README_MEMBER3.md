# Member 3 – Evaluation, Load Analysis & Documentation

This pack adds an evaluation workflow to the Bandwidth Meter and Traffic Analyzer project.
It does **not** replace the existing client, server, Mininet topology, or OVS extractor.

## Important
- `results/raw_measurements.csv` is a blank data-entry template, not experimental evidence.
- Do not commit invented or sample values as real results.
- Run the experiments and enter measured values before generating final charts.
- Keep each run separate (for example T1-R1, T1-R2, T1-R3).

## Folder contents
- `evaluation/test_plan.md`: proposed test matrix and procedure.
- `evaluation/analyze_results.py`: computes application metrics, OVS metrics, comparisons, and charts.
- `evaluation/requirements.txt`: Python plotting dependency.
- `results/raw_measurements.csv`: blank measurement template.
- `docs/methodology.md`: report-ready methodology draft.
- `docs/results_analysis_TEMPLATE.md`: prompts for writing up actual findings.
- `docs/conclusion_TEMPLATE.md`: conclusion template.

## How to use
From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r evaluation/requirements.txt
python3 evaluation/analyze_results.py
```

The script reads `results/raw_measurements.csv`, writes `results/comparison.csv`,
and saves charts under `results/charts/`.

## CSV columns
- `run_id`: unique run identifier, e.g. T1-R1
- `test_case`: e.g. T1
- `payload_size_bytes`: configured UDP datagram size (as passed to client)
- `target_rate_pps`: configured target packets per second
- `duration_s`: common measurement interval in seconds
- `app_packets_sent`: packets sent by client for this run
- `app_packets_received`: unique packets received by server for this run
- `app_payload_bytes_received`: bytes received at the application (UDP datagram bytes)
- `ovs_packets_delta`: matching OVS flow packet counter after minus before
- `ovs_bytes_delta`: matching OVS flow byte counter after minus before
- `notes`: optional notes

Use the same test interval and exact flow in both application and OVS measurements.
If OVS counters are cumulative, subtract the before snapshot from the after snapshot.
Ensure the selected OVS flow counts the traffic once at a clearly documented point
(e.g. ingress or egress), not multiple rules that count the same packets.

## Important measurement caveats
- Application bytes here should be defined consistently. The provided server counts
  complete received UDP datagrams, including the 12-byte sequence/timestamp header.
- OVS byte counters may include different protocol headers depending on where and
  how the flow is counted. Thus OVS throughput and application throughput need not
  be numerically identical.
- The current shared server implementation may not account for missing final packets
  unless the expected client packet count is supplied, and its simple gap logic can
  miscount reordering/duplicates. Validate/fix this before treating loss as definitive.
- OVS flow counters are not automatically end-to-end packet-loss measurements.
  Compare OVS packet counts with client/server counts only after confirming flow
  direction, topology, and counter location.
