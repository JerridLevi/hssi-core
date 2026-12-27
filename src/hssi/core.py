"""
HSSI Core — 5 irreducible load-bearing mechanisms.

1. Two-level weighted geometric mean with ε-clip
2. Hard constitutional floor + C¹ smoothstep circuit breaker on A_min
3. Four-channel diagnostic tuple ⟨H, M, T, Z⟩
4. Tier gate (physical + binary freedom)
5. Fail-closed non-atrophy gate (enforced via attestation status)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple
import math


# ---------------------------------------------------------------------------
# Enums for the four-channel tuple
# ---------------------------------------------------------------------------

class MeasurementStatus(str, Enum):
    VERIFIED = "VERIFIED"
    DEGRADED = "DEGRADED"
    UNVERIFIED = "UNVERIFIED"
    CONTRADICTORY = "CONTRADICTORY"


class ThreatTier(str, Enum):
    TIER_0 = "0"          # Clear / Nominal
    TIER_1 = "1"          # Routine Stressor
    TIER_2 = "2"          # Slow-Drift Advisory (Phase-2; stubbed)
    TIER_3A = "3A"        # Physical Evolutionary Filter Alert
    TIER_3B = "3B"        # Constitutional Coercion Alert


class AuthorizationState(str, Enum):
    NORMAL = "NORMAL"
    RESTRICTED_3A = "RESTRICTED_3A"
    UNVERIFIED_HOLD = "UNVERIFIED_HOLD"
    EXPIRED = "EXPIRED"


# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------

@dataclass
class SystemState:
    """Minimal Day-1 state vector. All values in [0, 100]."""
    R: float          # Existential Resilience (pillar)
    A_cognitive: float
    A_exit_dissent: float
    C: float          # Cooperative Synergy (pillar)
    F: float          # Flourishing (pillar)
    # Optional sub-metrics for future expansion; ignored on Day 1 if absent
    R_risk: Optional[float] = None
    R_eco: Optional[float] = None
    R_redundancy: Optional[float] = None
    # Physical hazard flag (independent verification required for 3A)
    physical_hazard_verified: bool = False
    # Human non-atrophy attestation flag
    human_override_attested: bool = True
    # Simple 90-day slope (points/year). Negative = decay.
    slope_R: float = 0.0
    slope_A: float = 0.0
    slope_C: float = 0.0
    slope_F: float = 0.0


@dataclass
class OracleTuple:
    """Four-channel diagnostic output. Never collapse into a single scalar."""
    H: float
    M: MeasurementStatus
    T: ThreatTier
    Z: AuthorizationState
    # Diagnostic extras (not part of the formal 4-tuple but useful)
    A_min: float = 0.0
    P_dystopia: float = 1.0
    pillars: Dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "H": round(self.H, 4),
            "M": self.M.value,
            "T": self.T.value,
            "Z": self.Z.value,
            "A_min": round(self.A_min, 4),
            "P_dystopia": round(self.P_dystopia, 6),
            "pillars": {k: round(v, 4) for k, v in self.pillars.items()},
        }


# ---------------------------------------------------------------------------
# Mechanism 1: Two-level weighted geometric mean with ε-clip
# ---------------------------------------------------------------------------

def geometric_mean(values: List[float], weights: Optional[List[float]] = None, eps: float = 1.0) -> float:
    """
    Weighted geometric mean with lower-bound clipping.
    Any value ≤ eps is treated as eps so the product never goes to literal zero
    from a single missing sensor (M status handles that separately).
    """
    if not values:
        raise ValueError("values must be non-empty")
    n = len(values)
    if weights is None:
        weights = [1.0 / n] * n
    if len(weights) != n:
        raise ValueError("weights length must match values")
    if abs(sum(weights) - 1.0) > 1e-9:
        # Normalize for safety
        s = sum(weights)
        weights = [w / s for w in weights]

    log_sum = 0.0
    for v, w in zip(values, weights):
        clipped = max(float(v), eps)
        log_sum += w * math.log(clipped)
    return math.exp(log_sum)


def compute_pillar(sub_metrics: List[float], weights: Optional[List[float]] = None) -> float:
    """Pillar score from its sub-metrics (Day-1 default: equal weights)."""
    return geometric_mean(sub_metrics, weights)


# ---------------------------------------------------------------------------
# Mechanism 2: P_dystopia circuit breaker (C¹ smoothstep)
# ---------------------------------------------------------------------------

def compute_p_dystopia(A_min: float, beta: float = 0.25) -> float:
    """
    Globally C¹-continuous dual-branch cubic smoothstep.
    A_min ≥ 65 → 1.0
    50 ≤ A_min < 65 → smooth taper to 0.75
    A_min < 50 → collapse toward 0
    """
    A_min = float(A_min)
    if A_min >= 65.0:
        return 1.0
    if A_min >= 50.0:
        z = max(0.0, min(1.0, (65.0 - A_min) / 15.0))
        return 1.0 - beta * (3.0 * z * z - 2.0 * z * z * z)
    # A_min < 50
    u = max(0.0, min(1.0, A_min / 50.0))
    return (1.0 - beta) * (3.0 * u * u - 2.0 * u * u * u)


# ---------------------------------------------------------------------------
# Master H calculation
# ---------------------------------------------------------------------------

def compute_h(
    R: float,
    A: float,
    C: float,
    F: float,
    P_dystopia: float,
    weights: Tuple[float, float, float, float] = (0.30, 0.25, 0.25, 0.20),
) -> float:
    """
    H(t) = (R^wR × A^wA × C^wC × F^wF) × P_dystopia
    """
    pillars = [R, A, C, F]
    # Geometric mean of the four pillars
    base = geometric_mean(pillars, list(weights))
    return base * P_dystopia


# ---------------------------------------------------------------------------
# Mechanism 4: Tier classification (Day-1 simplified)
# ---------------------------------------------------------------------------

def classify_tier(
    H: float,
    A_min: float,
    physical_hazard_verified: bool,
    slope_R: float = 0.0,
    slope_A: float = 0.0,
    slope_C: float = 0.0,
    slope_F: float = 0.0,
    slope_threshold: float = -2.0,  # points per year, Day-1 heuristic
) -> ThreatTier:
    """
    Day-1 tier gate:
    - 3B if A_min < 50 (coercion)
    - 3A only on independently verified physical hazard
    - 2 if any pillar slope is strongly negative (stub for Phase-2 HAC)
    - 1 if H is mediocre but freedom intact
    - 0 if healthy
    """
    if A_min < 50.0:
        return ThreatTier.TIER_3B
    if physical_hazard_verified:
        return ThreatTier.TIER_3A
    # Simple negative slope check (Phase-2 will replace with HAC/CUSUM)
    if min(slope_R, slope_A, slope_C, slope_F) < slope_threshold:
        return ThreatTier.TIER_2
    if H >= 70.0:
        return ThreatTier.TIER_0
    return ThreatTier.TIER_1


def determine_authorization(
    tier: ThreatTier,
    M: MeasurementStatus,
) -> AuthorizationState:
    if M in (MeasurementStatus.UNVERIFIED, MeasurementStatus.CONTRADICTORY):
        return AuthorizationState.UNVERIFIED_HOLD
    if tier == ThreatTier.TIER_3B:
        return AuthorizationState.EXPIRED
    if tier == ThreatTier.TIER_3A:
        return AuthorizationState.RESTRICTED_3A
    return AuthorizationState.NORMAL


# ---------------------------------------------------------------------------
# Full Oracle evaluation
# ---------------------------------------------------------------------------

def evaluate(state: SystemState, M: MeasurementStatus = MeasurementStatus.VERIFIED) -> OracleTuple:
    """
    Produce the four-channel diagnostic tuple from a SystemState.
    """
    # A_min for the circuit breaker (dissent rights, not temporary physical mobility)
    A_min = min(state.A_cognitive, state.A_exit_dissent)

    # Pillar A is the geometric mean of its two freedom components for Day-1
    A = geometric_mean([state.A_cognitive, state.A_exit_dissent])

    P_dyst = compute_p_dystopia(A_min)
    H = compute_h(state.R, A, state.C, state.F, P_dyst)

    # Fail-closed: if human override is not attested, force UNVERIFIED
    if not state.human_override_attested:
        M = MeasurementStatus.UNVERIFIED

    tier = classify_tier(
        H=H,
        A_min=A_min,
        physical_hazard_verified=state.physical_hazard_verified,
        slope_R=state.slope_R,
        slope_A=state.slope_A,
        slope_C=state.slope_C,
        slope_F=state.slope_F,
    )
    Z = determine_authorization(tier, M)

    return OracleTuple(
        H=H,
        M=M,
        T=tier,
        Z=Z,
        A_min=A_min,
        P_dystopia=P_dyst,
        pillars={"R": state.R, "A": A, "C": state.C, "F": state.F},
    )
