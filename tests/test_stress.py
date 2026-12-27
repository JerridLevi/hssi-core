"""Tests for the t-copula stress engine."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import numpy as np
from hssi.stress import (
    sample_t_copula,
    sample_gaussian_copula,
    run_t_copula_stress,
    run_gaussian_stress,
    evaluate_population,
    uniforms_to_scores,
    MarginalSpec,
)


def test_t_copula_shape_and_range():
    U = sample_t_copula(n=500, rho=0.5, df=5.0, dim=4, rng=np.random.default_rng(0))
    assert U.shape == (500, 4)
    assert np.all(U > 0) and np.all(U < 1)


def test_gaussian_copula_shape():
    U = sample_gaussian_copula(n=300, rho=0.0, dim=4, rng=np.random.default_rng(1))
    assert U.shape == (300, 4)


def test_uniforms_to_scores_bounds():
    U = sample_gaussian_copula(n=200, rho=0.3, dim=4, rng=np.random.default_rng(2))
    marginals = [MarginalSpec(70, 12), MarginalSpec(65, 15), MarginalSpec(68, 11), MarginalSpec(66, 13)]
    scores = uniforms_to_scores(U, marginals)
    for s in scores:
        assert s.min() >= 1.0
        assert s.max() <= 100.0


def test_independent_vs_stress_cvar_direction():
    """Under stronger lower-tail dependence, CVaR of H should not improve."""
    base = run_gaussian_stress(n=8000, rho=0.0, seed=10)
    stress = run_t_copula_stress(n=8000, rho=0.85, df=3.0, seed=10)
    # Mean H stays similar; left tail of H should be worse or equal under stress
    assert stress.cvar05_H <= base.cvar05_H + 2.0  # tolerance for sampling noise


def test_result_to_dict():
    r = run_t_copula_stress(n=2000, rho=0.5, df=5.0, seed=3)
    d = r.to_dict()
    assert "mean_H" in d and "cvar05_H" in d
    assert d["df"] == 5.0


if __name__ == "__main__":
    test_t_copula_shape_and_range()
    test_gaussian_copula_shape()
    test_uniforms_to_scores_bounds()
    test_independent_vs_stress_cvar_direction()
    test_result_to_dict()
    print("All stress tests passed.")
