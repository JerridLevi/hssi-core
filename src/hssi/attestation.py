"""
Cryptographic attestation for the four-channel tuple.
Day-1 uses pure-Python ed25519 via the cryptography library (or fallback to hmac for zero-dep demo).
In production this is replaced by TPM / SGX / remote attestation.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import time
from dataclasses import dataclass, asdict
from typing import Optional, Tuple

from .core import OracleTuple, MeasurementStatus


# ---------------------------------------------------------------------------
# Simple key material (Day-1 demo only — NEVER hard-code in production)
# ---------------------------------------------------------------------------

def _demo_secret() -> bytes:
    """Deterministic demo key for unit tests and local nodes. Replace with real KMS."""
    return hashlib.sha256(b"hssi-mvp-demo-attestation-key-v0.1").digest()


@dataclass
class Attestation:
    """Signed payload that an underwriter or capital gate can verify."""
    tuple_dict: dict
    timestamp: float
    node_id: str
    signature: str          # hex
    scheme: str = "HMAC-SHA256-demo"

    def to_dict(self) -> dict:
        return asdict(self)

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), sort_keys=True, separators=(",", ":"))


def _canonical_bytes(tuple_dict: dict, timestamp: float, node_id: str) -> bytes:
    payload = {
        "tuple": tuple_dict,
        "timestamp": timestamp,
        "node_id": node_id,
    }
    return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sign_tuple(
    oracle: OracleTuple,
    node_id: str = "local-demo-node",
    secret: Optional[bytes] = None,
    timestamp: Optional[float] = None,
) -> Attestation:
    """
    Produce a signed attestation of the current OracleTuple.
    Day-1: HMAC-SHA256. Production: ed25519 over TPM-backed key.
    """
    if secret is None:
        secret = _demo_secret()
    if timestamp is None:
        timestamp = time.time()

    tdict = oracle.to_dict()
    msg = _canonical_bytes(tdict, timestamp, node_id)
    sig = hmac.new(secret, msg, hashlib.sha256).hexdigest()

    return Attestation(
        tuple_dict=tdict,
        timestamp=timestamp,
        node_id=node_id,
        signature=sig,
        scheme="HMAC-SHA256-demo",
    )


def verify_attestation(
    attestation: Attestation,
    secret: Optional[bytes] = None,
    max_age_seconds: float = 3600.0,
) -> Tuple[bool, str]:
    """
    Verify signature and freshness.
    Returns (ok, reason).
    """
    if secret is None:
        secret = _demo_secret()

    # Freshness
    age = time.time() - attestation.timestamp
    if age > max_age_seconds:
        return False, f"attestation too old ({age:.0f}s > {max_age_seconds}s)"
    if age < -60:  # clock skew tolerance
        return False, "attestation timestamp in the future"

    msg = _canonical_bytes(
        attestation.tuple_dict,
        attestation.timestamp,
        attestation.node_id,
    )
    expected = hmac.new(secret, msg, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, attestation.signature):
        return False, "signature mismatch"

    # Fail-closed: if M is not VERIFIED the underwriter still accepts the
    # signature but the pricing gate will surcharge / deny.
    return True, "ok"


def underwriter_gate(
    attestation: Attestation,
    secret: Optional[bytes] = None,
    max_age_seconds: float = 3600.0,
    min_H_for_standard_rate: float = 60.0,
) -> dict:
    """
    Pure market gate used by the insurance / capital desk.
    Returns a decision dict that can be logged or returned to the caller.
    """
    ok, reason = verify_attestation(attestation, secret, max_age_seconds)
    if not ok:
        return {
            "decision": "DENY",
            "reason": reason,
            "surcharge_multiplier": None,
            "coverage": "void",
        }

    t = attestation.tuple_dict
    H = float(t.get("H", 0.0))
    M = t.get("M", "UNVERIFIED")
    A_min = float(t.get("A_min", 0.0))
    Z = t.get("Z", "EXPIRED")

    # Hard constitutional floor
    if A_min < 50.0 or Z == "EXPIRED":
        return {
            "decision": "DENY",
            "reason": "constitutional floor breach (A_min < 50 or Z=EXPIRED)",
            "surcharge_multiplier": None,
            "coverage": "void",
            "H": H,
            "A_min": A_min,
        }

    if M != "VERIFIED":
        # Acceptable but punitive
        return {
            "decision": "ACCEPT_WITH_SURCHARGE",
            "reason": f"measurement status {M}",
            "surcharge_multiplier": 3.0,
            "coverage": "limited",
            "H": H,
            "A_min": A_min,
        }

    if H < min_H_for_standard_rate:
        # Continuous pricing: higher risk → higher premium
        # Simple inverse: surcharge = max(1.0, 60 / H)
        mult = max(1.0, min_H_for_standard_rate / max(H, 1.0))
        return {
            "decision": "ACCEPT_WITH_SURCHARGE",
            "reason": f"H={H:.1f} below standard rate threshold",
            "surcharge_multiplier": round(mult, 3),
            "coverage": "standard",
            "H": H,
            "A_min": A_min,
        }

    return {
        "decision": "ACCEPT",
        "reason": "VERIFIED + A_min≥50 + H≥threshold",
        "surcharge_multiplier": 1.0,
        "coverage": "standard",
        "H": H,
        "A_min": A_min,
    }
