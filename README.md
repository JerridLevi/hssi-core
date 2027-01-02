# hssi-core — Minimum Viable Engine for the Humanity Survival Score Index (HSSI v1.7.2)

**[Concept DOI: 10.5281/zenodo.24686411](https://doi.org/10.5281/zenodo.24686411)** • **[License: MIT](LICENSE)** • **Python 3.10+** • **[Launch 1-Click Cloud Demo (GitHub Codespaces)](https://codespaces.new/JerridLevi/hssi-core)** • **[1-Page Executive Brief](docs/EXECUTIVE_BRIEF.md)**

> **Stop Rogue AI Agents at Machine Speed — No Slow Treaties Required.**  
> *No fresh 5-minute safety lease → no privileged agent action, API call, payment, or compute allocation.*

`hssi-core` is the open-source, treaty-independent reference implementation of the **Humanity Survival Score Index (HSSI v1.7.2)**—designed so open-source builders, compute providers, AI safety auditors, and liability insurers can deploy verifiable human-protective guardrails within 90 days without waiting for slow diplomatic treaties or centralized global authorities.

## Core Mechanisms Implemented

* **Weighted Geometric Aggregation (`src/hssi/core.py`):** Evaluates four non-substitutable pillars—Existential Resilience (R), Autonomous Agency (A), Cooperative Synergy (C), and Psychological & Biological Flourishing (F)—so material survival or simulated contentment can never mask coercion.
* **Globally C¹ Dual-Branch Smoothstep Circuit Breaker (`P_dystopia`):** Enforces a hard 50/100 Constitutional Floor on Cognitive Liberty (`A_cognitive`) and Exit/Dissent Rights (`A_exit_dissent`), collapsing `H(t)` toward zero and triggering `Tier 3B / Z = EXPIRED` when freedom is breached.
* **Four-Channel Diagnostic Tuple `⟨H(t), M(t), T(t), Z(t)⟩`:** Strictly separates System Health `H(t)` from Measurement Assurance `M(t)` (`VERIFIED`, `DEGRADED`, `UNVERIFIED`, `CONTRADICTORY`), Threat Classification `T(t)` (`0–3B`), and Emergency Authorization `Z(t)`.
* **Expiring Safety-Evidence Capability Lease (`src/hssi/lease_gate.py`):** Enforces *No fresh 5-minute safety lease → no privileged agent action* at external API, payment, and compute gateways, with single-key human emergency revocation and zero verbs restricting human speech or movement.
* **Underwriter & Capital Pricing Gate (`src/hssi/attestation.py` & `examples/underwriter_demo.py`):** Translates signed `⟨H, M, T, Z⟩` tuples directly into insurance underwriting and compute-access pricing (`ACCEPT`, `ACCEPT_WITH_SURCHARGE`, or `DENY` / coverage void).
* **Phase-2 t-Copula Tail-Stress Engine (`src/hssi/stress.py`):** Quantifies joint left-tail collapse amplification (`CVaR₀.₀₅(H)`) when pillars degrade simultaneously.

## Quickstart

```bash
pip install -e ".[dev]"
make test          # Run unit tests
make demo          # Run Oracle + Underwriter gate demo
make agent-demo    # Run MCP-style autonomous agent lease demo
make coercion      # Verify Tier 3B / A_min < 50 voids coverage
make stress        # Run Student-t copula tail-stress comparison table
```

## Full Technical Whitepaper & Companion Lightpaper

Read the complete **HSSI v1.7.2 Whitepaper & v1.7.2 Lite Field Guide** by Jerrid Levi on Zenodo: https://doi.org/10.5281/zenodo.24686411
