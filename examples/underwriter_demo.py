#!/usr/bin/env python3
"""
Day 60-90: Underwriter / capital gate demo.
Shows how insurance pricing becomes the enforcement surface.
"""

import json
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from hssi.sensors import (
    example_nordic_proxy,
    example_coercion_proxy,
    example_unverified_proxy,
    MinimalSensors,
)
from hssi.core import evaluate
from hssi.attestation import sign_tuple, underwriter_gate


PROFILES = {
    "healthy": example_nordic_proxy(),
    "coercion": example_coercion_proxy(),
    "unverified": example_unverified_proxy(),
    "mediocre": MinimalSensors(
        R=55.0, A_cognitive=62.0, A_exit_dissent=58.0, C=60.0, F=58.0
    ),
}


def main():
    print("HSSI MVP — Underwriter Gate Simulation")
    print("=" * 60)
    for name, sensors in PROFILES.items():
        oracle = evaluate(sensors.to_state())
        att = sign_tuple(oracle, node_id=f"node-{name}")
        decision = underwriter_gate(att)
        print(f"\nProfile: {name}")
        print(f"  H={oracle.H:.1f}  A_min={oracle.A_min:.1f}  M={oracle.M.value}  T={oracle.T.value}  Z={oracle.Z.value}")
        print(f"  Decision: {decision['decision']}")
        print(f"  Reason:   {decision['reason']}")
        if decision.get("surcharge_multiplier") is not None:
            print(f"  Surcharge multiplier: {decision['surcharge_multiplier']}×")
        print(f"  Coverage: {decision.get('coverage')}")


if __name__ == "__main__":
    main()
