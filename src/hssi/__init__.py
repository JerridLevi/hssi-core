"""
HSSI Core MVP — Radical Simplification (5 irreducible mechanisms)
90-Day Build Flywheel: Day 0-30 library + sensors
Phase-2 diagnostic: t-copula stress engine
"""

from .core import (
    compute_pillar,
    compute_h,
    compute_p_dystopia,
    classify_tier,
    OracleTuple,
    MeasurementStatus,
    ThreatTier,
    AuthorizationState,
    SystemState,
)
from .attestation import Attestation, sign_tuple, verify_attestation
from .sensors import MinimalSensors, load_sensors_from_dict
from .stress import (
    MarginalSpec,
    StressResult,
    sample_t_copula,
    sample_gaussian_copula,
    run_t_copula_stress,
    run_gaussian_stress,
    stress_grid,
    print_stress_table,
)

__version__ = "0.1.0-mvp"
__all__ = [
    "compute_pillar",
    "compute_h",
    "compute_p_dystopia",
    "classify_tier",
    "OracleTuple",
    "MeasurementStatus",
    "ThreatTier",
    "AuthorizationState",
    "SystemState",
    "Attestation",
    "sign_tuple",
    "verify_attestation",
    "MinimalSensors",
    "load_sensors_from_dict",
    "MarginalSpec",
    "StressResult",
    "sample_t_copula",
    "sample_gaussian_copula",
    "run_t_copula_stress",
    "run_gaussian_stress",
    "stress_grid",
    "print_stress_table",
]
