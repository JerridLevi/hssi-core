"""Unit tests for the five irreducible mechanisms."""

import math
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from hssi.core import (
    geometric_mean,
    compute_p_dystopia,
    compute_h,
    evaluate,
    SystemState,
    MeasurementStatus,
    ThreatTier,
    AuthorizationState,
)
from hssi.sensors import (
    example_nordic_proxy,
    example_coercion_proxy,
    example_unverified_proxy,
)
from hssi.attestation import sign_tuple, verify_attestation, underwriter_gate


def test_geometric_mean_equal_weights():
    assert abs(geometric_mean([100, 100, 100]) - 100.0) < 1e-9
    # One low value must pull the mean down hard
    g = geometric_mean([100, 100, 1.0])
    assert g < 22.0  # roughly 100^(2/3) * 1^(1/3) ≈ 21.54


def test_p_dystopia_boundaries():
    assert compute_p_dystopia(70) == 1.0
    assert compute_p_dystopia(65) == 1.0
    p50 = compute_p_dystopia(50)
    assert abs(p50 - 0.75) < 1e-6
    p0 = compute_p_dystopia(0)
    assert abs(p0) < 1e-9
    # Continuity at 50
    assert abs(compute_p_dystopia(50.0) - compute_p_dystopia(49.999)) < 0.01


def test_h_collapses_under_low_A():
    # High R/C/F cannot save a zeroed A
    H_good = compute_h(80, 80, 80, 80, 1.0)
    H_bad = compute_h(90, 10, 80, 80, compute_p_dystopia(10))
    assert H_good > 70
    assert H_bad < 15


def test_nordic_like_profile():
    sensors = example_nordic_proxy()
    state = sensors.to_state()
    oracle = evaluate(state)
    assert oracle.H > 75
    assert oracle.M == MeasurementStatus.VERIFIED
    assert oracle.T == ThreatTier.TIER_0
    assert oracle.Z == AuthorizationState.NORMAL
    assert oracle.A_min >= 65
    assert abs(oracle.P_dystopia - 1.0) < 1e-9


def test_coercion_collapses():
    sensors = example_coercion_proxy()
    state = sensors.to_state()
    oracle = evaluate(state)
    assert oracle.A_min < 50
    assert oracle.T == ThreatTier.TIER_3B
    assert oracle.Z == AuthorizationState.EXPIRED
    assert oracle.H < 40  # geometric + circuit breaker (A_min=35 → strong collapse)


def test_unverified_forces_hold():
    sensors = example_unverified_proxy()
    state = sensors.to_state()
    oracle = evaluate(state)
    assert oracle.M == MeasurementStatus.UNVERIFIED
    assert oracle.Z == AuthorizationState.UNVERIFIED_HOLD


def test_attestation_roundtrip():
    sensors = example_nordic_proxy()
    oracle = evaluate(sensors.to_state())
    att = sign_tuple(oracle, node_id="test-node-1")
    ok, reason = verify_attestation(att)
    assert ok, reason


def test_underwriter_denies_coercion():
    sensors = example_coercion_proxy()
    oracle = evaluate(sensors.to_state())
    att = sign_tuple(oracle)
    decision = underwriter_gate(att)
    assert decision["decision"] == "DENY"
    assert "constitutional floor" in decision["reason"]


def test_underwriter_accepts_healthy():
    sensors = example_nordic_proxy()
    oracle = evaluate(sensors.to_state())
    att = sign_tuple(oracle)
    decision = underwriter_gate(att)
    assert decision["decision"] == "ACCEPT"
    assert decision["surcharge_multiplier"] == 1.0


if __name__ == "__main__":
    test_geometric_mean_equal_weights()
    test_p_dystopia_boundaries()
    test_h_collapses_under_low_A()
    test_nordic_like_profile()
    test_coercion_collapses()
    test_unverified_forces_hold()
    test_attestation_roundtrip()
    test_underwriter_denies_coercion()
    test_underwriter_accepts_healthy()
    print("All core tests passed.")
