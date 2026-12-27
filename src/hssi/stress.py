"""
t-Copula Stress Engine for HSSI (Phase-2 diagnostic).

Holds marginal distributions of R, A, C, F fixed and varies only the
dependence structure via a Student-t copula. Reports the left tail of H
so that joint-crash amplification is visible.

This is a diagnostic / stress-test tool, not a real-time gate.
The constitutional floor and geometric mean remain the Day-1 controls.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple
import numpy as np
from scipy.stats import norm, t as student_t

from .core import compute_p_dystopia


# ---------------------------------------------------------------------------
# Copula samplers
# ---------------------------------------------------------------------------

def _corr_matrix(rho: float, dim: int = 4) -> np.ndarray:
    """Equicorrelation matrix with off-diagonal rho."""
    Sigma = np.full((dim, dim), float(rho))
    np.fill_diagonal(Sigma, 1.0)
    return Sigma


def sample_gaussian_copula(
    n: int,
    rho: float = 0.0,
    dim: int = 4,
    rng: Optional[np.random.Generator] = None,
) -> np.ndarray:
    """Return U ~ Gaussian copula, shape (n, dim), entries in (0,1)."""
    rng = rng or np.random.default_rng()
    Sigma = _corr_matrix(rho, dim)
    z = rng.multivariate_normal(np.zeros(dim), Sigma, size=n)
    return norm.cdf(z)


def sample_t_copula(
    n: int,
    rho: float = 0.5,
    df: float = 5.0,
    dim: int = 4,
    rng: Optional[np.random.Generator] = None,
) -> np.ndarray:
    """
    Return U ~ Student-t copula, shape (n, dim).
    Lower df → stronger tail dependence.
    """
    if df <= 2:
        raise ValueError("df must be > 2 for finite variance of the multivariate t")
    rng = rng or np.random.default_rng()
    Sigma = _corr_matrix(rho, dim)
    z = rng.multivariate_normal(np.zeros(dim), Sigma, size=n)
    chi = rng.chisquare(df, size=n) / df
    t_samples = z / np.sqrt(chi)[:, None]
    return student_t.cdf(t_samples, df)


# ---------------------------------------------------------------------------
# Marginal transforms
# ---------------------------------------------------------------------------

@dataclass
class MarginalSpec:
    """Normal marginal mapped into [eps, 100]."""
    mean: float = 75.0
    sd: float = 12.0
    eps: float = 1.0  # lower clip for geometric mean stability


def uniforms_to_scores(
    U: np.ndarray,
    marginals: Sequence[MarginalSpec],
) -> List[np.ndarray]:
    """
    Probability-integral transform: U[:, i] → score_i via inverse normal CDF.
    """
    if U.shape[1] != len(marginals):
        raise ValueError("U columns must match number of marginals")
    scores = []
    for i, m in enumerate(marginals):
        z = norm.ppf(np.clip(U[:, i], 1e-6, 1.0 - 1e-6))
        s = np.clip(m.mean + m.sd * z, m.eps, 100.0)
        scores.append(s)
    return scores


# ---------------------------------------------------------------------------
# H evaluation on a population
# ---------------------------------------------------------------------------

def _vectorized_h(
    R: np.ndarray,
    A: np.ndarray,
    C: np.ndarray,
    F: np.ndarray,
    weights: Tuple[float, float, float, float] = (0.30, 0.25, 0.25, 0.20),
) -> np.ndarray:
    """Compute H for every row. A is used both as pillar and as A_min input."""
    wR, wA, wC, wF = weights
    # P_dystopia is scalar function; vectorise with listcomp (fast enough for N~1e5)
    P = np.array([compute_p_dystopia(float(a)) for a in A])
    log_base = wR * np.log(R) + wA * np.log(A) + wC * np.log(C) + wF * np.log(F)
    return np.exp(log_base) * P


@dataclass
class StressResult:
    """Summary statistics of H under one dependence scenario."""
    name: str
    n: int
    rho: float
    df: Optional[float]
    mean_H: float
    cvar05_H: float
    pct_A_below_50: float
    pct_H_below_30: float
    pct_H_below_10: float
    pct_H_below_5: float
    mean_pillars: Dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "n": self.n,
            "rho": self.rho,
            "df": self.df,
            "mean_H": round(self.mean_H, 3),
            "cvar05_H": round(self.cvar05_H, 3),
            "pct_A_below_50": round(self.pct_A_below_50, 2),
            "pct_H_below_30": round(self.pct_H_below_30, 2),
            "pct_H_below_10": round(self.pct_H_below_10, 2),
            "pct_H_below_5": round(self.pct_H_below_5, 2),
            "mean_pillars": {k: round(v, 2) for k, v in self.mean_pillars.items()},
        }


def evaluate_population(
    R: np.ndarray,
    A: np.ndarray,
    C: np.ndarray,
    F: np.ndarray,
    name: str = "scenario",
    rho: float = 0.0,
    df: Optional[float] = None,
) -> StressResult:
    H = _vectorized_h(R, A, C, F)
    n = len(H)
    k = max(1, int(np.ceil(0.05 * n)))
    cvar = float(np.mean(np.sort(H)[:k]))
    return StressResult(
        name=name,
        n=n,
        rho=rho,
        df=df,
        mean_H=float(np.mean(H)),
        cvar05_H=cvar,
        pct_A_below_50=float(np.mean(A < 50.0) * 100.0),
        pct_H_below_30=float(np.mean(H < 30.0) * 100.0),
        pct_H_below_10=float(np.mean(H < 10.0) * 100.0),
        pct_H_below_5=float(np.mean(H < 5.0) * 100.0),
        mean_pillars={
            "R": float(np.mean(R)),
            "A": float(np.mean(A)),
            "C": float(np.mean(C)),
            "F": float(np.mean(F)),
        },
    )


# ---------------------------------------------------------------------------
# High-level stress engine
# ---------------------------------------------------------------------------

DEFAULT_MARGINALS = [
    MarginalSpec(mean=70.0, sd=14.0),  # R
    MarginalSpec(mean=65.0, sd=16.0),  # A  (heavier left tail by default)
    MarginalSpec(mean=68.0, sd=13.0),  # C
    MarginalSpec(mean=66.0, sd=14.0),  # F
]


def run_t_copula_stress(
    n: int = 20000,
    rho: float = 0.6,
    df: float = 4.0,
    marginals: Optional[Sequence[MarginalSpec]] = None,
    seed: Optional[int] = 42,
    name: Optional[str] = None,
) -> StressResult:
    """
    Draw n samples from a t-copula with equicorrelation rho and degrees
    of freedom df, map through the supplied marginals, and return the
    left-tail summary of H.
    """
    rng = np.random.default_rng(seed)
    marginals = list(marginals or DEFAULT_MARGINALS)
    U = sample_t_copula(n, rho=rho, df=df, dim=len(marginals), rng=rng)
    R, A, C, F = uniforms_to_scores(U, marginals)
    label = name or f"t-copula df={df}, ρ={rho}"
    return evaluate_population(R, A, C, F, name=label, rho=rho, df=df)


def run_gaussian_stress(
    n: int = 20000,
    rho: float = 0.0,
    marginals: Optional[Sequence[MarginalSpec]] = None,
    seed: Optional[int] = 42,
    name: Optional[str] = None,
) -> StressResult:
    """Gaussian-copula counterpart (asymptotically zero tail dependence)."""
    rng = np.random.default_rng(seed)
    marginals = list(marginals or DEFAULT_MARGINALS)
    U = sample_gaussian_copula(n, rho=rho, dim=len(marginals), rng=rng)
    R, A, C, F = uniforms_to_scores(U, marginals)
    label = name or f"Gaussian ρ={rho}"
    return evaluate_population(R, A, C, F, name=label, rho=rho, df=None)


def stress_grid(
    n: int = 15000,
    rhos: Sequence[float] = (0.0, 0.4, 0.7, 0.9),
    dfs: Sequence[float] = (3.0, 5.0, 10.0),
    marginals: Optional[Sequence[MarginalSpec]] = None,
    seed: int = 42,
) -> List[StressResult]:
    """
    Convenience grid: independent + Gaussian + several t-copula stresses.
    Returns a list of StressResult ordered for easy comparison.
    """
    results: List[StressResult] = []
    # Independent baseline
    results.append(run_gaussian_stress(n=n, rho=0.0, marginals=marginals, seed=seed, name="Independent"))
    # Gaussian moderate
    results.append(run_gaussian_stress(n=n, rho=0.55, marginals=marginals, seed=seed + 1, name="Gaussian ρ=0.55"))
    # t-copula grid
    for i, df in enumerate(dfs):
        for j, rho in enumerate(rhos):
            if rho == 0.0:
                continue  # already covered
            results.append(
                run_t_copula_stress(
                    n=n,
                    rho=rho,
                    df=df,
                    marginals=marginals,
                    seed=seed + 10 + i * 10 + j,
                    name=f"t df={df} ρ={rho}",
                )
            )
    return results


def print_stress_table(results: Sequence[StressResult]) -> None:
    """Pretty-print a comparison table."""
    hdr = f"{'Scenario':<26} {'E[H]':>7} {'CVaR05':>8} {'%A<50':>7} {'%H<30':>7} {'%H<10':>7} {'%H<5':>6}"
    print(hdr)
    print("-" * len(hdr))
    for r in results:
        print(
            f"{r.name:<26} {r.mean_H:7.1f} {r.cvar05_H:8.1f} "
            f"{r.pct_A_below_50:6.1f}% {r.pct_H_below_30:6.1f}% "
            f"{r.pct_H_below_10:6.1f}% {r.pct_H_below_5:5.1f}%"
        )
