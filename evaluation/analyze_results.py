#!/usr/bin/env python3
"""Analyze Member 3 CSV measurements and generate comparison output/charts."""

from pathlib import Path
import csv
import sys

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "results" / "raw_measurements.csv"
OUTPUT = ROOT / "results" / "comparison.csv"
CHART_DIR = ROOT / "results" / "charts"

REQUIRED = [
    "run_id", "test_case", "payload_size_bytes", "target_rate_pps", "duration_s",
    "app_packets_sent", "app_packets_received", "app_payload_bytes_received",
    "ovs_packets_delta", "ovs_bytes_delta", "notes"
]

def number(row, key):
    value = row.get(key, "").strip()
    if value == "":
        raise ValueError(f"Missing value in column '{key}'")
    return float(value)

def main():
    if not INPUT.exists():
        sys.exit(f"Input file not found: {INPUT}")

    with INPUT.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED if c not in (reader.fieldnames or [])]
        if missing:
            sys.exit("CSV is missing required columns: " + ", ".join(missing))
        rows = list(reader)

    rows = [r for r in rows if any((v or "").strip() for v in r.values())]
    if not rows:
        sys.exit(
            "No measurements found. Fill results/raw_measurements.csv with actual "
            "experiment data, then run this script again."
        )

    output_rows = []
    for row in rows:
        try:
            duration = number(row, "duration_s")
            sent = number(row, "app_packets_sent")
            received = number(row, "app_packets_received")
            app_bytes = number(row, "app_payload_bytes_received")
            ovs_packets = number(row, "ovs_packets_delta")
            ovs_bytes = number(row, "ovs_bytes_delta")
        except ValueError as exc:
            sys.exit(f"Run {row.get('run_id', '?')}: {exc}")

        if duration <= 0:
            sys.exit(f"Run {row.get('run_id', '?')}: duration_s must be > 0")
        if sent < 0 or received < 0 or app_bytes < 0 or ovs_packets < 0 or ovs_bytes < 0:
            sys.exit(f"Run {row.get('run_id', '?')}: counters cannot be negative")
        if received > sent:
            sys.exit(
                f"Run {row.get('run_id', '?')}: received packets exceed sent packets. "
                "Check run boundaries, duplicates, and server state."
            )

        loss = ((sent - received) / sent * 100) if sent else 0.0
        app_mbps = app_bytes * 8 / duration / 1_000_000
        ovs_mbps = ovs_bytes * 8 / duration / 1_000_000
        diff = abs(ovs_mbps - app_mbps)
        relative = (diff / ovs_mbps * 100) if ovs_mbps > 0 else ""

        output_rows.append({
            "run_id": row["run_id"],
            "test_case": row["test_case"],
            "payload_size_bytes": row["payload_size_bytes"],
            "target_rate_pps": row["target_rate_pps"],
            "duration_s": duration,
            "app_packets_sent": int(sent),
            "app_packets_received": int(received),
            "app_packet_loss_pct": round(loss, 4),
            "ovs_packets_delta": int(ovs_packets),
            "app_throughput_mbps": round(app_mbps, 6),
            "ovs_throughput_mbps": round(ovs_mbps, 6),
            "throughput_abs_difference_mbps": round(diff, 6),
            "throughput_relative_difference_pct": (
                round(relative, 4) if relative != "" else ""
            ),
            "notes": row.get("notes", "")
        })

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(output_rows[0].keys()))
        writer.writeheader()
        writer.writerows(output_rows)

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("CSV comparison created. Install matplotlib to generate charts:")
        print("  pip install -r evaluation/requirements.txt")
        print(f"Output: {OUTPUT}")
        return

    CHART_DIR.mkdir(parents=True, exist_ok=True)

    # Throughput comparison by run
    labels = [r["run_id"] for r in output_rows]
    x = list(range(len(labels)))
    width = 0.38
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar([i - width/2 for i in x],
           [r["app_throughput_mbps"] for r in output_rows],
           width, label="Application")
    ax.bar([i + width/2 for i in x],
           [r["ovs_throughput_mbps"] for r in output_rows],
           width, label="OVS")
    ax.set_xticks(x, labels, rotation=30, ha="right")
    ax.set_ylabel("Throughput (Mbps)")
    ax.set_title("Application vs OVS Throughput")
    ax.legend()
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "throughput.png", dpi=160)
    plt.close(fig)

    # Packet loss by run
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(labels, [r["app_packet_loss_pct"] for r in output_rows])
    ax.set_ylabel("Packet loss (%)")
    ax.set_title("Application-Level Packet Loss")
    ax.tick_params(axis="x", rotation=30)
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "packet_loss.png", dpi=160)
    plt.close(fig)

    # Absolute throughput difference
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(labels, [r["throughput_abs_difference_mbps"] for r in output_rows])
    ax.set_ylabel("Absolute difference (Mbps)")
    ax.set_title("Throughput Measurement Difference")
    ax.tick_params(axis="x", rotation=30)
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "measurement_error.png", dpi=160)
    plt.close(fig)

    print(f"Processed {len(output_rows)} measurement runs.")
    print(f"Comparison CSV: {OUTPUT}")
    print(f"Charts: {CHART_DIR}")

if __name__ == "__main__":
    main()
