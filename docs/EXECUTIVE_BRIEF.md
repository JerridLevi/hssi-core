# HSSI v1.7.2 — 1-Page Executive Brief

**Problem:** Autonomous AI agents now execute API calls, code, payments, and compute workloads at machine speed. Slow diplomatic treaties cannot react in time, while centralized surveillance crackdowns create a brittle "Stifleness Trap" that destroys human agency and institutional feedback.

**Solution:** The **Humanity Survival Score Index (HSSI v1.7.2)** separates **diagnosis** from **enforcement** into two open-source, treaty-independent primitives implemented in `hssi-core`:

1. **HSSI-Gate (`src/hssi/lease_gate.py`) — Runtime Capability Leases:**
   Enforces *"No fresh 5-minute safety lease → no privileged agent action"* at external API, payment, IAM, and GPU gateways. Leases are cryptographically signed, scope-bound, capped at a hard 300-second ceiling, fail-closed on missing telemetry (`UNVERIFIED`), and revocable instantly via a single-key human stop. It contains zero verbs capable of restricting human speech, movement, or dissent.
2. **HSSI-Oracle (`src/hssi/core.py` & `src/hssi/attestation.py`) — Underwriter & Audit Telemetry:**
   Outputs a four-channel diagnostic tuple `⟨H(t), M(t), T(t), Z(t)⟩` separating **System Health** `H(t)` from **Measurement Assurance** `M(t)`, **Threat Tier** `T(t)`, and **Authorization State** `Z(t)`. Four non-substitutable pillars—Resilience (`R`), Agency (`A`), Cooperation (`C`), and Flourishing (`F`)—are aggregated via weighted geometric mean and gated by a globally C¹ smoothstep circuit breaker (`P_dystopia`) with a hard `50/100` Constitutional Floor on cognitive liberty and exit/dissent rights. Signed tuples map directly to AI liability insurance and compute pricing (`ACCEPT`, `ACCEPT_WITH_SURCHARGE`, or `DENY`).

**Why It Can Be Tested Today (No Treaties Required):**
* **Agent Builders:** Wrap high-risk MCP or API tools with `ExternalResourceGate` (`examples/agent_lease_demo.py`).
* **AI Liability Underwriters & Compute Providers:** Price signed safety telemetry directly (`examples/underwriter_demo.py`).
* **Safety Researchers:** Run the 20-test verification suite in 10 seconds via GitHub Codespaces (`make test`).

> **Version & Calibration Note:** `src/hssi/core.py` implements the canonical v1.7+ C¹ cubic smoothstep (`0.75 * (3u² - 2u³)` below `A_min = 50`). Table B.4.1 in the frozen v1.7.2 PDF retains the earlier v1.6 linear sub-50 benchmark table; the recalculated matrix (`1984`: 0.1, `BNW`: 4.1, `Pax Romana`: 0.8, `Global`: 36.3; `Nordic`: 80.8 unchanged) is queued for v1.8 once external peer review of v1.7.2 is collected.

* **Full Whitepaper & Lite Field Guide (Zenodo):** https://doi.org/10.5281/zenodo.24686411
* **Source Code & Verification Suite:** https://github.com/JerridLevi/hssi-core
