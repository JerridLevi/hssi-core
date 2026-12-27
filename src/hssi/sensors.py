"""
Minimal Day-1 sensor schema.
Only four top-level pillars + the two freedom components required for A_min.
All other sub-metrics are optional and ignored until Phase 2.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

from .core import SystemState


@dataclass
class MinimalSensors:
    """
    Day-1 required inputs. All scores are expected in [0, 100].
    """
    R: float                    # Existential Resilience (aggregate or proxy)
    A_cognitive: float          # Cognitive liberty / speech / encryption
    A_exit_dissent: float       # Practical exit + whistleblower protection
    C: float                    # Cooperative Synergy
    F: float                    # Flourishing (HALE + deaths-of-despair inverse)
    # Optional
    physical_hazard_verified: bool = False
    human_override_attested: bool = True
    slope_R: float = 0.0
    slope_A: float = 0.0
    slope_C: float = 0.0
    slope_F: float = 0.0

    def to_state(self) -> SystemState:
        return SystemState(
            R=self.R,
            A_cognitive=self.A_cognitive,
            A_exit_dissent=self.A_exit_dissent,
            C=self.C,
            F=self.F,
            physical_hazard_verified=self.physical_hazard_verified,
            human_override_attested=self.human_override_attested,
            slope_R=self.slope_R,
            slope_A=self.slope_A,
            slope_C=self.slope_C,
            slope_F=self.slope_F,
        )


def load_sensors_from_dict(d: Dict[str, Any]) -> MinimalSensors:
    """Load from a plain dict (JSON, YAML, CSV row, etc.)."""
    required = ["R", "A_cognitive", "A_exit_dissent", "C", "F"]
    for k in required:
        if k not in d:
            raise KeyError(f"missing required sensor field: {k}")
    return MinimalSensors(
        R=float(d["R"]),
        A_cognitive=float(d["A_cognitive"]),
        A_exit_dissent=float(d["A_exit_dissent"]),
        C=float(d["C"]),
        F=float(d["F"]),
        physical_hazard_verified=bool(d.get("physical_hazard_verified", False)),
        human_override_attested=bool(d.get("human_override_attested", True)),
        slope_R=float(d.get("slope_R", 0.0)),
        slope_A=float(d.get("slope_A", 0.0)),
        slope_C=float(d.get("slope_C", 0.0)),
        slope_F=float(d.get("slope_F", 0.0)),
    )


# ---------------------------------------------------------------------------
# Reference proxy mappings (illustrative only — replace with real feeds)
# ---------------------------------------------------------------------------

def example_nordic_proxy() -> MinimalSensors:
    """Illustrative high-agency, high-flourishing profile (not a real measurement)."""
    return MinimalSensors(
        R=78.0,
        A_cognitive=85.0,
        A_exit_dissent=82.0,
        C=80.0,
        F=84.0,
        human_override_attested=True,
    )


def example_coercion_proxy() -> MinimalSensors:
    """Illustrative low-agency profile that must collapse H."""
    return MinimalSensors(
        R=90.0,          # high material survival
        A_cognitive=35.0,
        A_exit_dissent=40.0,
        C=55.0,
        F=60.0,
        human_override_attested=True,
    )


def example_unverified_proxy() -> MinimalSensors:
    """Missing human-override attestation → force UNVERIFIED."""
    return MinimalSensors(
        R=70.0,
        A_cognitive=70.0,
        A_exit_dissent=70.0,
        C=70.0,
        F=70.0,
        human_override_attested=False,
    )
