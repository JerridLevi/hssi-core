#!/usr/bin/env python3
"""
Day 30-60 reference telemetry publisher.
Appends signed OracleTuples to a local append-only JSONL log.
In production this would push to a public transparency log / IPFS / S3.
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from hssi.sensors import load_sensors_from_dict, example_nordic_proxy
from hssi.core import evaluate
from hssi.attestation import sign_tuple


DEFAULT_LOG = Path(__file__).parent / "tuples.jsonl"


def publish(sensors_dict: dict, node_id: str, log_path: Path) -> dict:
    sensors = load_sensors_from_dict(sensors_dict)
    oracle = evaluate(sensors.to_state())
    att = sign_tuple(oracle, node_id=node_id)
    record = {
        "published_at": time.time(),
        "attestation": att.to_dict(),
    }
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "a") as f:
        f.write(json.dumps(record, separators=(",", ":")) + "\n")
    return record


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sensors", type=str, help="JSON sensor file")
    parser.add_argument("--node-id", default="telemetry-node-01")
    parser.add_argument("--log", type=str, default=str(DEFAULT_LOG))
    args = parser.parse_args()

    if args.sensors:
        with open(args.sensors) as f:
            data = json.load(f)
    else:
        # Demo payload
        data = {
            "R": 78.0,
            "A_cognitive": 85.0,
            "A_exit_dissent": 82.0,
            "C": 80.0,
            "F": 84.0,
            "human_override_attested": True,
        }

    record = publish(data, args.node_id, Path(args.log))
    print(json.dumps(record, indent=2))
    print(f"\nAppended to {args.log}")


if __name__ == "__main__":
    main()
