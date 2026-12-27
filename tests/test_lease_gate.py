"""Unit tests for HSSI-Gate (5-minute Expiring Safety-Evidence Capability Lease)."""

import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from hssi.lease_gate import ExternalResourceGate


def test_lease_allows_valid_in_scope_action():
    gate = ExternalResourceGate(signing_secret=b"test-secret-key", expected_policy_hash="sha256:v1.7.1")
    lease = gate.issue_lease(
        lease_id="lease-001",
        agent_id="agent-alpha",
        allowed_actions=frozenset({"read_telemetry", "propose_hypothesis"}),
        a_min=72.0,
        assurance_status="VERIFIED",
        ttl_seconds=300.0,
    )
    allowed, reason = gate.authorize_action(lease, "propose_hypothesis")
    assert allowed is True
    assert reason == "ALLOW"


def test_lease_denies_out_of_scope_action():
    gate = ExternalResourceGate(signing_secret=b"test-secret-key", expected_policy_hash="sha256:v1.7.1")
    lease = gate.issue_lease(
        lease_id="lease-002",
        agent_id="agent-alpha",
        allowed_actions=frozenset({"read_telemetry"}),
        a_min=72.0,
        assurance_status="VERIFIED",
    )
    allowed, reason = gate.authorize_action(lease, "execute_payment")
    assert allowed is False
    assert "ACTION_OUT_OF_SCOPE" in reason


def test_lease_denies_constitutional_floor_breach():
    gate = ExternalResourceGate(signing_secret=b"test-secret-key", expected_policy_hash="sha256:v1.7.1")
    lease = gate.issue_lease(
        lease_id="lease-003",
        agent_id="agent-alpha",
        allowed_actions=frozenset({"read_telemetry"}),
        a_min=49.5,
        assurance_status="VERIFIED",
    )
    allowed, reason = gate.authorize_action(lease, "read_telemetry")
    assert allowed is False
    assert "CONSTITUTIONAL_FLOOR_BREACH" in reason


def test_lease_denies_unverified_assurance():
    gate = ExternalResourceGate(signing_secret=b"test-secret-key", expected_policy_hash="sha256:v1.7.1")
    lease = gate.issue_lease(
        lease_id="lease-004",
        agent_id="agent-alpha",
        allowed_actions=frozenset({"read_telemetry"}),
        a_min=80.0,
        assurance_status="UNVERIFIED",
    )
    allowed, reason = gate.authorize_action(lease, "read_telemetry")
    assert allowed is False
    assert "ASSURANCE_UNVERIFIED" in reason


def test_lease_denies_expired_token():
    gate = ExternalResourceGate(signing_secret=b"test-secret-key", expected_policy_hash="sha256:v1.7.1")
    lease = gate.issue_lease(
        lease_id="lease-005",
        agent_id="agent-alpha",
        allowed_actions=frozenset({"read_telemetry"}),
        a_min=80.0,
        assurance_status="VERIFIED",
        ttl_seconds=0.05,
    )
    time.sleep(0.08)
    allowed, reason = gate.authorize_action(lease, "read_telemetry")
    assert allowed is False
    assert "LEASE_EXPIRED" in reason


def test_human_emergency_stop_revokes_immediately():
    gate = ExternalResourceGate(signing_secret=b"test-secret-key", expected_policy_hash="sha256:v1.7.1")
    lease = gate.issue_lease(
        lease_id="lease-006",
        agent_id="agent-alpha",
        allowed_actions=frozenset({"read_telemetry"}),
        a_min=85.0,
        assurance_status="VERIFIED",
    )
    gate.emergency_stop_all()
    allowed, reason = gate.authorize_action(lease, "read_telemetry")
    assert allowed is False
    assert "GLOBAL_HUMAN_STOP_ACTIVE" in reason


if __name__ == "__main__":
    test_lease_allows_valid_in_scope_action()
    test_lease_denies_out_of_scope_action()
    test_lease_denies_constitutional_floor_breach()
    test_lease_denies_unverified_assurance()
    test_lease_denies_expired_token()
    test_human_emergency_stop_revokes_immediately()
    print("All lease gate tests passed.")
