#!/usr/bin/env python3
"""
t-Copula stress engine demo.
Holds marginals fixed; varies only dependence. Reports left tail of H.
"""

import sys
import os
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from hssi.stress import (
    MarginalSpec,
    run_t_copula_stress,
    run_gaussian_stress,
    stress_grid,
    print_stress_table,
)


def main():
    print("HSSI t-Copula Stress Engine")
    print("=" * 70)
    print("Marginals held fixed. Only the dependence structure changes.\n")

    # Default heavier-left-tail marginals (R, A, C, F)
    results = stress_grid(
        n=12000,
        rhos=(0.4, 0.7, 0.9),
        dfs=(3.0, 5.0, 8.0),
        seed=42,
    )
    print_stress_table(results)

    print("\n--- Single extreme stress scenario ---")
    extreme = run_t_copula_stress(n=15000, rho=0.9, df=2.5, seed=7, name="EXTREME t df=2.5 ρ=0.9")
    print(json.dumps(extreme.to_dict(), indent=2))

    print("\n--- Independent baseline for comparison ---")
    base = run_gaussian_stress(n=15000, rho=0.0, seed=7, name="Independent")
    print(json.dumps(base.to_dict(), indent=2))


if __name__ == "__main__":
    main()
