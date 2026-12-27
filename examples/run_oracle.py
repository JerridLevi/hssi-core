#!/usr/bin/env python3
"""
Reference telemetry node (Day 30-60).
Reads a JSON sensor file, evaluates the Oracle, signs the tuple, prints it.
"""

import argparse
import json
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from hssi.sensors import load_sensors_from_dict, example_nordic_proxy, example_coercion_proxy
from hssi.core import evaluate, MeasurementStatus
from hssi.attestation import sign_tuple, underwriter_gate


def main():
    parser = argparse.ArgumentParser(description="HSSI MVP reference node")
    parser.add_argument("--sensors", type=str, help="Path to JSON sensor file")
    parser.add_argument("--demo", choices=["nordic", "coercion"], default="nordic")
    parser.add_argument("--node-id", type=str, default="demo-node-01")
    parser.add_argument("--underwriter", action="store_true", help="Also run the underwriter gate")
    args = parser.parse_args()

    if args.sensors:
        with open(args.sensors) as f:
            data = json.load(f)
        sensors = load_sensors_from_dict(data)
    elif args.demo == "coercion":
        sensors = example_coercion_proxy()
    else:
        sensors = example_nordic_proxy()

    state = sensors.to_state()
    oracle = evaluate(state)
    att = sign_tuple(oracle, node_id=args.node_id)

    print("=== Oracle Tuple ===")
    print(json.dumps(oracle.to_dict(), indent=2))
    print("\n=== Attestation ===")
    print(json.dumps(att.to_dict(), indent=2))

    if args.underwriter:
        decision = underwriter_gate(att)
        print("\n=== Underwriter Gate ===")
        print(json.dumps(decision, indent=2))


if __name__ == "__main__":
    main()
