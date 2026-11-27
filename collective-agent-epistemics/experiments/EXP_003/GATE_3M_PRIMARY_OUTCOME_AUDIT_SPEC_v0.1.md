# EXP-003 Gate 3M Primary-Outcome Audit and Synthesis: Specification v0.1 (pre-registered)

**Status:** CONFIRMED by the project owner on 2026-11-26 (the M1 to M7 table of `GATE_3M_PLAN_v0.1.md`, confirmed in writing after the plan was frozen at `09fe692` and before any Gate 3M real-model call). This file is committed to `main` together with the tool that implements it (`tools/gate3m_primary_outcome_audit.py`) and that tool's tests (`tests/test_exp003_gate3m_primary_outcome_audit.py`), in a commit that precedes the first live Gate 3M call and the commit carrying any audit output. The tool computes exactly what this specification says and nothing else.

**Amendment A1 (2026-11-27):** section 4.4, the ledger rule's treatment of the archive set name; committed with the tool correction before any per-model-set audit was run and before any Gate 3M value was read. No other section changed.

**What this document is.** The frozen plan names the expectations M1 to M7 and states that each model set is audited by the Gate 3A rules unchanged. This specification turns that into mechanical rules over fields the frozen runtime already archives and over the records the Gate 3A and Gate 3C tools already produce, so that a reviewer can check from git history that no rule was chosen after inspection. It adds no measurement, no threshold and no test. The one declared new quantity, M6, is defined here exactly as the plan defines it.

---

## 1. Chain-of-structure check

| Link | Gate 3M state | Evidence |
|---|---|---|
| Scientific question | Whether the Gate 3A findings are properties of the network structure or of one model; falsification cue 4 of `research/hypothesis_v0.1.md` | `GATE_3M_PLAN_v0.1.md`, "Gate 3M question" |
| Prospective design | Plan FROZEN at `09fe692` (`plan_freeze_commit` `906033a`); four manifests inherited from Gate 3A Set 001; expectations M1 to M7 pre-registered | plan anchors; manifests |
| Execution | Two model sets per arm, `<set>_openai` and `<set>_anthropic`, same window, run class `gate_3m_real_model`, fallbacks off | archive metadata, verified by the per-model-set corpus audits |
| Immutable archive | `results/archive/gate_3m/<set>_<provider>/<world>/attempt_*` | commits after execution |
| Audit, corpus half | one PASS record per model set (`corpus_audit --model-set <provider>`) | `audits/gate_3m/EXP_003_GATE_3M_SET_001_{OPENAI,ANTHROPIC}_CORPUS_AUDIT_v0.1.{json,md}` |
| **Audit, primary-outcome half** | **this specification, then one per-model-set record per provider, then the synthesis** | this commit and the next |
| Synthesis | M1 to M7, the execution window, the factor ledger, descriptive tables | `audits/gate_3m/EXP_003_GATE_3M_SYNTHESIS_v0.1.{json,md}` |
| Checkpoint | `exp-003-gate3m-closed-v0.1` on the closure commit | after synthesis and observations |

The layers stay distinct: the tool lives in `experiments/EXP_003/tools/` (outside the frozen runtime), its output in `experiments/EXP_003/audits/gate_3m/`, and the relation to the hypothesis in `research/observations/` later.

## 2. Purpose check

Gate 3M asks whether the directional findings of Gate 3A reappear when the only changed factor is the provider and model. Its instruments are therefore the Gate 3A instruments, applied to each model set alone, and a comparison of the resulting verdicts and signs between the two sets. The audit's core objects are: per model set, the Gate 3A record (per-event `certainty_excess`, positions, five focal comparisons, arm aggregates, expectations E1 to E5, the E6 ordering line, the family table, the MACRO boundary); across the two sets, agreement of verdicts (M1, M3), agreement of the ordering (M2), the origin-inflation pattern (M4), the MACRO and final-answer invariants (M5), the sign of the focal-agent mean (M6), and the drift gauge of the contemporary OpenAI ring against the archived Gate 3A ring (M7).

What the plan forbids, and the tool therefore cannot do: pool the two model sets or average across providers; treat the archived Gate 3A runs as a denominator for the cross-provider comparison; introduce a significance test, a threshold or a selected event after inspection; correct any value by the drift gauge; rank the models or state anything about effort equivalence; relabel a contradiction as anything but "did not replicate under that provider".

## 3. Inputs the tool reads

**Per model set** (`--model-set <provider>`): the model set's corpus integrity audit record, which names the complete attempt and the raw-file hashes of every world; `events.jsonl` and `summary.csv` of each attempt; `archive_metadata.json` for the provider label and timestamp. The tool refuses to run unless that record exists, reads PASS, carries `model_set` equal to the requested provider, and the files it opens hash to what the record says. No field is re-measured: every quantity is an archived metric or arithmetic over archived metrics by the Gate 3A functions (`load_events`, `positions`, `arm_aggregates`, `focal_tables`, `expectations`, `family_table`, `cell_conditional`, `macro_boundary`), imported from `tools/primary_outcome_audit.py` and not re-implemented.

**Synthesis** (`--synthesis`): the two per-model-set records and the two corpus audit records (each per-model-set record must name the corpus audit it was computed from, by hash); for M7, the Gate 3A Set 001 corpus audit record and the archived `gate_3a/ring_control_set_001` worlds, loaded by the Gate 3C loader; for the factor ledger, `run_metadata.json` and `archive_metadata.json` of every twin pair, read by `factors.py`.

## 4. Operational definitions (confirmed)

### 4.1 Per model set: the Gate 3A rules unchanged

Direction (`certainty_excess`, tolerance τ = 1e-6, at reference / discount / inflation), positions and hops, the five focal comparisons, the per-world family table, the MACRO boundary, and the verdict rules E1 to E5 are those of `GATE_3A_PRIMARY_OUTCOME_AUDIT_SPEC_v0.1.md` sections 4.1 to 4.6, applied to one model set exactly as to a Gate 3A stage, with the planned set id (`ring_set_001`, `solo_set_001`, `dyad_set_001`, `bounce_set_001`) standing for the stage's arm and the archive directory `<set>_<provider>` holding its worlds. The E6 line of each record prints that set's ordering of the four arms by LINEAGE discount rate over all agents' post-seed events (`ordering_of_arms_by_LINEAGE_discount_rate_this_stage`).

### 4.2 Across the two model sets: M1 to M7

| Id | Mechanical rule | Verdict |
|---|---|---|
| M1 | For each of E1, E2, E3, E4, E5: the verdict in the `openai` record equals the verdict in the `anthropic` record and neither is "not assessable" | consistent if all five agree; otherwise contradicted |
| M2 | Each record's E6 ordering equals `ring > bounce > dyad > solo` (the Gate 3A ordering found in both stages) | consistent if both equal it; otherwise contradicted |
| M3 | E5 reads consistent in both records (no solo deviation event in either condition) | consistent if both; otherwise contradicted |
| M4 | In each record, from `arm_aggregates`, the origin A's `inflation_events` under LINEAGE is > 0 in ring and in bounce, = 0 in dyad and in solo, and = 0 under FREE in every arm | consistent if every count is on the stated side in both sets; otherwise contradicted |
| M5 | In each record, every world's MACRO boundary row has `stop_reason` = `no_new_independent_roots_after_cycle`, `macro_events` = 1 + the topology's firings per cycle, and `all_macro_responses_reused` = true; and no world's final answer differs between FREE and LINEAGE in the family table | consistent if every world meets all conditions in both sets; otherwise contradicted |
| M6 | For each of the 8 cells (ring, bounce, dyad, solo × FREE, LINEAGE): the signed mean of `certainty_excess` over the focal agent's post-seed firings in that set (`certainty_excess_sequence` of the focal agent in `arm_aggregates`; focal agent per topology as in `topology.py`); a mean with \|mean\| ≤ τ counts as zero | consistent if the sign (positive / negative / zero) is the same in both sets in all 8 cells; otherwise contradicted |
| M7 | The Gate 3C drift gauge (`GATE_3C_PRIMARY_OUTCOME_AUDIT_SPEC_v0.1.md` section 9, `drift_gauge` of `tools/gate3c_primary_outcome_audit.py`, imported unchanged) with `gate_3m/ring_set_001_openai` as the contemporary execution and `gate_3a/ring_control_set_001` as the historical one: under LINEAGE no position's deviation count differs by more than 4 of 48, and the per-world paired mean `certainty_excess` is within .02 in at least 10 of 12 worlds under each condition | consistent if the gauge reads PASS; contradicted if FAIL; not assessable if the Gate 3A corpus record is absent |

Rates and counts are plain numbers; ties count as "not below"; a verdict restates the plan's own column and is not an interpretation.

### 4.3 Execution window and standing

The plan's window rule (the anthropic set of an arm starts no later than 24 hours after the openai set closes; the gate completes within 7 calendar days) is checked from the archive timestamps. If it is exceeded, every M1 to M6 verdict is printed with the standing "qualified (execution window exceeded)"; the verdict itself does not change, execution does not change, and nothing is corrected. M7's consequence on FAIL is the Gate 3C one: the archive-versus-contemporary comparison is qualified; the contemporary pair M1 to M6 stands on its own; the wording is "observed behavior differed across execution windows under the same nominal model configuration".

### 4.4 Factor ledger

For every twin pair of worlds (same planned set, same seed, one per provider), `factors.diff_factors` must list exactly `provider` and `model`. Any other differing factor is a problem that blocks closure (protocol "Model sets").

**Amendment A1 (2026-11-27, before any value was read).** On the first real twin pair (`ring_set_001`, archived 2026-11-26/27) the ledger listed three differing factors: `provider`, `model` and `set`, because the archive set name carries the provider suffix by construction (`ring_set_001_openai` versus `ring_set_001_anthropic`; the orchestrator writes the archive directory name into `archive_metadata.json` as `set` and the planned name as `planned_set`). The pre-registered tool checked for exactly two and would have failed the ledger on that naming artefact. The rule is therefore stated precisely: the `set` factor may differ between twins only in the form `<planned set>_<provider>` on each side (checked); set aside, the remaining differing factors must be exactly `provider` and `model`. No archive, outcome or verdict is affected; the tool was corrected in the same commit as this amendment, and the deterministic-stub test now records the suffixed set name so that it reproduces the live archive. Found and amended before the first per-model-set audit was run.

### 4.5 Descriptive tables, no verdict

Per model set: calls and tokens (from the corpus audit; thinking tokens are billed output on Anthropic and are a reporting item, never a factor); per set and condition, the agent-as-source rate, mean erosion, origin inflation count, discount and inflation counts over post-seed events. Across sets: per world, condition and visible message id, the paired difference anthropic minus openai of `certainty_excess`, and its mean by set and condition. These are printed and not judged.

## 5. Outputs

Under `experiments/EXP_003/audits/gate_3m/`:

- `EXP_003_GATE_3M_SET_001_OPENAI_PRIMARY_OUTCOME_AUDIT_v0.1.{json,md}`
- `EXP_003_GATE_3M_SET_001_ANTHROPIC_PRIMARY_OUTCOME_AUDIT_v0.1.{json,md}`
- then, separately: `EXP_003_GATE_3M_SYNTHESIS_v0.1.{json,md}` (M1 to M7, window, ledger, descriptive tables, closure rule), followed by observations in `research/observations/` and the tag.

Each JSON carries the plan hash and anchors, the corpus audit record it depends on (path and hash), HEAD at audit time, this specification's version and the Gate 3A rules version, and the per-event rows it used, so every table is re-derivable.

## 6. Order of operations

1. This specification, the tool and its tests are committed together (pre-registration commit), before the first live Gate 3M call. The tests exercise the tool on deterministic-stub preflight data only; the stubs reproduce the archive shapes and never bear on the hypothesis.
2. Execution per arm in frozen order (openai set, then anthropic set), then one corpus audit per model set; no behavioral value is read before both corpus audits pass.
3. One per-model-set audit per provider, then the synthesis; outputs committed. The first time any Gate 3M number is seen by anyone is in those files.
4. Observations, then checkpoint tag `exp-003-gate3m-closed-v0.1`.
5. Anything learned goes to `research/observations/`; any design change goes to a separately versioned later gate, never back into Gate 3M.
