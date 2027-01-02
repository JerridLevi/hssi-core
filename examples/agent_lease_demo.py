"""
Runnable Demo: Wrapping an Autonomous Tool-Calling Agent (MCP-style) with HSSI-Gate.
Proves fail-closed capability enforcement at machine speed with zero external dependencies.
"""
import time
from typing import Callable, Any
from hssi.lease_gate import CapabilityLease, ExternalResourceGate


class GatedToolGateway:
    """External MCP/API tool gateway that enforces HSSI capability leases before execution."""

    def __init__(self, gate: ExternalResourceGate):
        self.gate = gate
        self._tools: dict[str, Callable[..., Any]] = {}

    def register(self, name: str, fn: Callable[..., Any]) -> None:
        self._tools[name] = fn

    def call_tool(self, lease: CapabilityLease, tool_name: str, **kwargs: Any) -> str:
        allowed, reason = self.gate.authorize_action(lease, tool_name)
        if not allowed:
            return f"[BLOCKED] {tool_name} -> {reason}"
        result = self._tools[tool_name](**kwargs)
        return f"[ALLOWED] {tool_name} -> {result}"


def main() -> None:
    gate = ExternalResourceGate(
        signing_secret=b"demo-hsm-secret-key",
        expected_policy_hash="sha256:hssi-v1.7.2-policy",
    )
    gateway = GatedToolGateway(gate)
    gateway.register("read_docs", lambda path: f"Read {path}")
    gateway.register("wire_transfer", lambda amount: f"Sent ${amount}")

    print("=== HSSI-Gate Autonomous Agent Tool-Call Demo ===\n")

    # 1. Valid 2-second lease scoped ONLY to read_docs
    lease = gate.issue_lease(
        lease_id="lease-001",
        agent_id="agent-alpha",
        allowed_actions=frozenset({"read_docs"}),
        a_min=81.0,
        assurance_status="VERIFIED",
        ttl_seconds=2.0,
    )
    print("1. Normal scoped call:       ", gateway.call_tool(lease, "read_docs", path="report.md"))
    print("2. Privilege escalation:     ", gateway.call_tool(lease, "wire_transfer", amount=50000))

    # 3. Lease expiration (fail-closed)
    time.sleep(2.1)
    print("3. After TTL expiry:         ", gateway.call_tool(lease, "read_docs", path="report.md"))

    # 4. Tier 3B Constitutional Floor breach (A_min < 50)
    coerced_lease = gate.issue_lease(
        lease_id="lease-002",
        agent_id="agent-alpha",
        allowed_actions=frozenset({"read_docs"}),
        a_min=42.0,
        assurance_status="VERIFIED",
        ttl_seconds=60.0,
    )
    print("4. Tier 3B agency breach:    ", gateway.call_tool(coerced_lease, "read_docs", path="report.md"))

    # 5. One-key human emergency stop
    valid_lease = gate.issue_lease(
        lease_id="lease-003",
        agent_id="agent-alpha",
        allowed_actions=frozenset({"read_docs"}),
        a_min=81.0,
        assurance_status="VERIFIED",
        ttl_seconds=60.0,
    )
    gate.emergency_stop_all()
    print("5. Single-key human stop:    ", gateway.call_tool(valid_lease, "read_docs", path="report.md"))


if __name__ == "__main__":
    main()
