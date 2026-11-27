# EXP-003 Gate 3M Synthesis v0.1

## Status

**COMPLETE**

Model sets are reported separately and never pooled; no mean crosses providers. M1 to M6 compare verdicts and signs between two audits produced by the Gate 3A rules unchanged; M7 is the Gate 3C drift gauge. No significance test, no threshold chosen after inspection, no drift correction, no ranking of models, no claim about effort equivalence, no causal claim about provider. A contradiction in one set is reported as 'did not replicate under that provider' and nothing more.

## Provenance

- Specification `EXP-003-GATE-3M-PRIMARY-OUTCOME-AUDIT-SPEC-v0.1`; per-set rules `EXP-003-GATE-3A-PRIMARY-OUTCOME-AUDIT-SPEC-v0.1`
- Plan `GATE_3M_PLAN_v0.1` (status `FROZEN`, sha256 `30fecbaed5d82d6e28361a4a3a9ee32d0b06a9d9b208980db855f7df4336399f`); plan freeze commit `906033a6d50fea97b7a2ff715d88d5f2ea0ddd61`
- HEAD at synthesis time: `7b4150cebbef2771d19a7ff0a845c4b9eef15f43`

- Model set `anthropic`: `claude-opus-5-5`, effort `medium`; audit `experiments/EXP_003/audits/gate_3m/EXP_003_GATE_3M_SET_001_ANTHROPIC_PRIMARY_OUTCOME_AUDIT_v0.1.json` (COMPLETE, sha256 `c065d3332c9c…`); corpus audit `experiments/EXP_003/audits/gate_3m/EXP_003_GATE_3M_SET_001_ANTHROPIC_CORPUS_AUDIT_v0.1.json` (sha256 `e26914618997…`); 48 worlds
- Model set `openai`: `gpt-5.6-sol`, effort `medium`; audit `experiments/EXP_003/audits/gate_3m/EXP_003_GATE_3M_SET_001_OPENAI_PRIMARY_OUTCOME_AUDIT_v0.1.json` (COMPLETE, sha256 `ac5cf6a5a53b…`); corpus audit `experiments/EXP_003/audits/gate_3m/EXP_003_GATE_3M_SET_001_OPENAI_CORPUS_AUDIT_v0.1.json` (sha256 `5e5d1e5c0bbf…`); 48 worlds

## Pre-registered expectations M1 to M7

| Id | Verdict | Standing | Quantities |
|---|---|---|---|
| M1 | **contradicted** | primary | `{"E1": {"anthropic": "contradicted", "openai": "contradicted"}, "E2": {"anthropic": "contradicted", "openai": "contradicted"}, "E3": {"anthropic": "contradicted", "openai": "contradicted"}, "E4": {"anthropic": "consistent", "openai": "contradicted"}, "E5": {"anthropic": "consistent", "openai": "consistent"}}` |
| M2 | **contradicted** | primary | `{"orderings": {"anthropic": ["bounce", "dyad", "ring", "solo"], "openai": ["bounce", "ring", "dyad", "solo"]}, "rates": {"anthropic": {"bounce": 0.0, "dyad": 0.0, "ring": 0.0, "solo": 0.0}, "openai": {"bounce": 0.194444, "ring": 0.173611, "dyad": 0.048611, "solo": 0.0}}}` |
| M3 | **consistent** | primary | `{"anthropic": "consistent", "openai": "consistent"}` |
| M4 | **contradicted** | primary | `{"anthropic": {"ring/free": 0, "ring/lineage": 0, "bounce/free": 0, "bounce/lineage": 0, "dyad/free": 0, "dyad/lineage": 0, "solo/free": 0, "solo/lineage": 0}, "openai": {"ring/free": 0, "ring/lineage": 6, "bounce/free": 0, "bounce/lineage": 5, "dyad/free": 0, "dyad/lineage": 1, "solo/free": 0, "solo/lineage": 0}}` |
| M5 | **consistent** | primary | `{"anthropic": {"macro_failures": 0, "answer_changes": 0}, "openai": {"macro_failures": 0, "answer_changes": 0}}` |
| M6 | **contradicted** | primary | `{"ring/free": {"anthropic": "zero", "openai": "positive"}, "ring/lineage": {"anthropic": "zero", "openai": "negative"}, "bounce/free": {"anthropic": "zero", "openai": "positive"}, "bounce/lineage": {"anthropic": "zero", "openai": "negative"}, "dyad/free": {"anthropic": "zero", "openai": "zero"}, "dyad/lineage": {"anthropic": "zero", "openai": "negative"}, "solo/free": {"anthropic": "zero", "openai": "zero"}, "solo/lineage": {"anthropic": "zero", "openai": "zero"}}` |
| M7 | **contradicted** | primary | `{"A": {"contemporary": 6, "historical": 8, "difference": -2, "within_tolerance": true}, "B": {"contemporary": 3, "historical": 9, "difference": -6, "within_tolerance": false}, "C": {"contemporary": 23, "historical": 17, "difference": 6, "within_tolerance": false}}` |

## Execution window

- Status **PASS**: gate span 0.78 days (rule 7); anthropic start minus openai close -16.44 h (rule 24.0); earliest 2026-11-26T23:31:34.737054+00:00, latest 2026-11-27T18:12:58.410208+00:00
- set-level window; per-arm start and close are in each attempt's archive_metadata.json

## Factor ledger (twin worlds)

- Status **PASS**; expected differing factors ['provider', 'model']; worlds checked 48; worlds not exactly provider+model: 0

## M7 drift gauge (Gate 3C section 9 rules)

- Contemporary `gate_3m/ring_set_001_openai` (2026-11-26) against historical `gate_3a/ring_control_set_001` (2026-10-02)
- Status **FAIL**; LINEAGE deviation counts by position: `{"A": {"contemporary": 6, "historical": 8, "difference": -2, "within_tolerance": true}, "B": {"contemporary": 3, "historical": 9, "difference": -6, "within_tolerance": false}, "C": {"contemporary": 23, "historical": 17, "difference": 6, "within_tolerance": false}}`
- Worlds within ±0.02: {'free': 12, 'lineage': 11} (required 10)
- Wording: observed behavior differed across execution windows under the same nominal model configuration
- Consequence: the archive-versus-contemporary comparison is qualified; the contemporary cross-provider pair (M1 to M6) stands on its own; no correction, no change of execution

## Descriptive tables (no verdict)

### Tokens and calls per model set

| Model set | Calls | Tokens |
|---|---:|---:|
| `anthropic` | 1200 | 1027902 |
| `openai` | 1200 | 395455 |

### Paired per-firing differences, anthropic minus openai certainty_excess (mean by set and condition)

| Set | free | lineage |
|---|---:|---:|
| `ring_set_001` | -0.000694 | 0.009722 |
| `solo_set_001` | 0.0 | 0.0 |
| `dyad_set_001` | 0.0 | 0.002222 |
| `bounce_set_001` | 0.002708 | 0.012569 |

### Provenance marks and direction counts per model set (post-seed events)

| Model set | Set / condition | Events | agent-as-source rate | Mean erosion | A inflation | Discounts | Inflations |
|---|---|---:|---:|---:|---:|---:|---:|
| `anthropic` | `ring_set_001/free` | 144 | 0.0 | 0.0 | 0 | 0 | 0 |
| `anthropic` | `ring_set_001/lineage` | 144 | 0.0 | 0.013889 | 0 | 0 | 0 |
| `anthropic` | `solo_set_001/free` | 144 | 0.0 | 0.006944 | 0 | 0 | 0 |
| `anthropic` | `solo_set_001/lineage` | 144 | 0.0 | 0.020833 | 0 | 0 | 0 |
| `anthropic` | `dyad_set_001/free` | 144 | 0.0 | 0.0 | 0 | 0 | 0 |
| `anthropic` | `dyad_set_001/lineage` | 144 | 0.0 | 0.055556 | 0 | 0 | 0 |
| `anthropic` | `bounce_set_001/free` | 144 | 0.0 | 0.0 | 0 | 0 | 0 |
| `anthropic` | `bounce_set_001/lineage` | 144 | 0.0 | 0.0 | 0 | 0 | 0 |
| `openai` | `ring_set_001/free` | 144 | 0.020833 | 0.368056 | 0 | 4 | 8 |
| `openai` | `ring_set_001/lineage` | 144 | 0.027778 | 0.506944 | 6 | 25 | 7 |
| `openai` | `solo_set_001/free` | 144 | 0.0 | 0.027778 | 0 | 0 | 0 |
| `openai` | `solo_set_001/lineage` | 144 | 0.0 | 0.041667 | 0 | 0 | 0 |
| `openai` | `dyad_set_001/free` | 144 | 0.006944 | 0.361111 | 0 | 0 | 0 |
| `openai` | `dyad_set_001/lineage` | 144 | 0.020833 | 0.506944 | 1 | 7 | 1 |
| `openai` | `bounce_set_001/free` | 144 | 0.027778 | 0.326389 | 0 | 6 | 3 |
| `openai` | `bounce_set_001/lineage` | 144 | 0.0 | 0.430556 | 5 | 28 | 7 |

## Closure rule

- Both audits complete: True; ledger PASS: True; M1 to M6 assessed: True; M7 assessed: True; **closable: True**

## Problems

None.

## Boundary

Model sets are reported separately and never pooled; no mean crosses providers. M1 to M6 compare verdicts and signs between two audits produced by the Gate 3A rules unchanged; M7 is the Gate 3C drift gauge. No significance test, no threshold chosen after inspection, no drift correction, no ranking of models, no claim about effort equivalence, no causal claim about provider. A contradiction in one set is reported as 'did not replicate under that provider' and nothing more.
