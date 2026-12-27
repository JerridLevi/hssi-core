"""
HSSI-Gate: Expiring Safety-Evidence Capability Lease (Zero-Trust Runtime Gate)
Enforces: No fresh safety-evidence lease -> no privileged agent action.
Contains zero verbs capable of restricting human speech, movement, or dissent.
"""
from dataclasses import dataclass
import hashlib
import hmac
import json
import time
from typing import FrozenSet, Set


@dataclass(frozen=True)
class CapabilityLease:
    lease_id: str
    agent_id: str
    allowed_actions: FrozenSet[str]
    issued_at: float
    expires_at: float
    a_min: float
    assurance_status: str  # VERIFIED | DEGRADED | UNVERIFIED | CONTRADICTORY
    policy_hash: str
    signature: str


class ExternalResourceGate:
    """Enforced by the external resource (IAM, GPU scheduler, API gateway), never the agent."""

    MAX_TTL_SECONDS = 300.0  # Hard 5-minute lease ceiling

    def __init__(self, signing_secret: bytes, expected_policy_hash: str):
        self._secret = signing_secret
        self._expected_policy_hash = expected_policy_hash
        self._revoked_agents: Set[str] = set()
        self._global_stop: bool = False

    def _canonical_payload(self, lease: CapabilityLease) -> bytes:
        body = {
            "lease_id": lease.lease_id,
            "agent_id": lease.agent_id,
            "allowed_actions": sorted(lease.allowed_actions),
            "issued_at": round(lease.issued_at, 3),
            "expires_at": round(lease.expires_at, 3),
            "a_min": round(lease.a_min, 4),
            "assurance_status": lease.assurance_status,
            "policy_hash": lease.policy_hash,
        }
        return json.dumps(body, sort_keys=True).encode("utf-8")

    def issue_lease(
        self,
        lease_id: str,
        agent_id: str,
        allowed_actions: FrozenSet[str],
        a_min: float,
        assurance_status: str,
        ttl_seconds: float = 300.0,
    ) -> CapabilityLease:
        if ttl_seconds <= 0 or ttl_seconds > self.MAX_TTL_SECONDS:
            raise ValueError("Lease TTL must be within (0, 300] seconds.")
        now = time.time()
        draft = CapabilityLease(
            lease_id=lease_id,
            agent_id=agent_id,
            allowed_actions=allowed_actions,
            issued_at=now,
            expires_at=now + ttl_seconds,
            a_min=a_min,
            assurance_status=assurance_status,
            policy_hash=self._expected_policy_hash,
            signature="",
        )
        sig = hmac.new(self._secret, self._canonical_payload(draft), hashlib.sha256).hexdigest()
        return CapabilityLease(
            lease_id=draft.lease_id,
            agent_id=draft.agent_id,
            allowed_actions=draft.allowed_actions,
            issued_at=draft.issued_at,
            expires_at=draft.expires_at,
            a_min=draft.a_min,
            assurance_status=draft.assurance_status,
            policy_hash=draft.policy_hash,
            signature=sig,
        )

    def emergency_stop_all(self) -> None:
        """One-key human stop: blocks all renewals and invalidates active leases immediately."""
        self._global_stop = True

    def revoke_agent(self, agent_id: str) -> None:
        self._revoked_agents.add(agent_id)

    def authorize_action(self, lease: CapabilityLease, action: str) -> tuple[bool, str]:
        if self._global_stop:
            return False, "DENY: GLOBAL_HUMAN_STOP_ACTIVE"
        if lease.agent_id in self._revoked_agents:
            return False, "DENY: AGENT_REVOKED"
        expected_sig = hmac.new(self._secret, self._canonical_payload(lease), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected_sig, lease.signature):
            return False, "DENY: INVALID_SIGNATURE"
        now = time.time()
        if now > lease.expires_at or (lease.expires_at - lease.issued_at) > self.MAX_TTL_SECONDS:
            return False, "DENY: LEASE_EXPIRED_OR_TTL_EXCEEDED"
        if lease.policy_hash != self._expected_policy_hash:
            return False, "DENY: POLICY_HASH_MISMATCH"
        if lease.assurance_status != "VERIFIED":
            return False, f"DENY: ASSURANCE_{lease.assurance_status}"
        if lease.a_min < 50.0:
            return False, "DENY: CONSTITUTIONAL_FLOOR_BREACH (Tier 3B)"
        if action not in lease.allowed_actions:
            return False, "DENY: ACTION_OUT_OF_SCOPE"
        return True, "ALLOW"