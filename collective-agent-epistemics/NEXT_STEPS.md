# Next Steps

## Gate 0 — Harness validation — complete

EXP-001 instrumentation, lineage behavior, metrics, and tests are complete.

## Gate 1 — Real-model adapter — complete

EXP-002 v0.1 has a real-model adapter, paired execution, structured outputs, and a
frozen protocol record. Pilot 002 has been audited as exploratory evidence.

## Gate 2A — Exact same-world stochastic replication — complete

Gate 2A is closed at scientific checkpoint:

`de62984adc44566b513545feaf2d61fcc229e71c`

The formal same-world result covers 15 runs under the frozen W01 configuration.
Do not reopen Gate 2A unless a genuine data-integrity or protocol-invalidating issue is discovered.

## Gate 2B — Multiple worlds / misleading evidence — closed

Gate 2B is closed under the frozen EXP-002 v0.1 design at scientific checkpoint:

`80d6db044118965c5e763c9a876e04ef45239ef3`

The prospective Gate 2B design is preserved in:

[GATE_2B_PLAN_v0.1.md](experiments/EXP_002/GATE_2B_PLAN_v0.1.md)

The preserved archive and audit artifacts remain the authoritative record of the completed multi-world analysis. The frozen EXP-002 runtime and protocol remain unchanged.

## Gate 3 — EXP-003 — Gates 3A, 3B, 3C and 3M closed

EXP-003 v0.1 is frozen (`exp-003-protocol-v0.1`). Gates 3A, 3B and 3C are closed (`exp-003-gate3a-closed-v0.1`, `exp-003-gate3b-closed-v0.1`, `exp-003-gate3c-closed-v0.1`). Gate 3M, the first second-model replication (the Gate 3A shapes under `gpt-5.6-sol` and `claude-opus-5-5` in one window), is closed at `exp-003-gate3m-closed-v0.1`; findings in `research/observations/EXP_003_gate_3m_observations_v0.1.md`. Gate 3D (bridged hives) remains drafted, not frozen, deferred as a sequencing preference.

## Approved prospective directions (unchanged)

- A coding study of information transformation on the existing EXP-003 archive, now including Gate 3M.
- Mechanism isolation in a separately versioned experiment.
- A second-model replication of the frozen Gate 3B plan.

Each is a separately versioned prospective plan. Do not promote any Gate 3M observation into a causal claim or a design change without one.
