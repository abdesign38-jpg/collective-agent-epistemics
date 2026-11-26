# EXP-003 Gate 3M Prospective Plan v0.1: Second Provider, Matched Topologies

## Status

**FROZEN.** Anchors filled in the plan commit `906033a6d50fea97b7a2ff715d88d5f2ea0ddd61`, which this status flip names as `plan_freeze_commit`; JSON twin set to `FROZEN` in this commit. Gates 3A and 3C are closed (`exp-003-gate3a-closed-v0.1`, `exp-003-gate3c-closed-v0.1`). No Gate 3M real-model call had been made before this commit; the Anthropic smoke run (run class `smoke_technical`, 7 calls, never archived) preceded it and is recorded in the smoke report held by the owner, not in the repository.

Gate 3M may be frozen now: it requires Gate 3A closed (`exp-003-gate3a-closed-v0.1`) and takes Gate 3C's closure (`exp-003-gate3c-closed-v0.1`, `4cc8afc`) as its derivation anchor. It does not require Gate 3D; Gate 3D's plan is unchanged and its deferral reason stands. The research index names a second-model replication as one of the owner's approved next steps; this plan is the first of them, on the Gate 3A shapes rather than Gate 3B because Gate 3A has the simplest pre-registered descriptive findings to replicate and the cheapest arms.

**Placement under the repository structure.** Under `research/REPOSITORY_RESEARCH_STRUCTURE_v0.2.md`, a new experiment number is required only when the scientific design materially changes (evidence roots, topology, re-grounding, detachment, information visibility, lineage or MACRO semantics, the non-interaction control, agent population structure). Gate 3M changes none of these: every arm, world, prompt, schema, probe setting and execution policy is a Gate 3A arm, and the only new factor is the provider and model, which [protocol.md](protocol.md) "Model layer" already defines as a model set within EXP-003 (`<set>_<provider>`, reported separately, never pooled). Gate 3M is therefore a gate of EXP-003, archived under `results/archive/gate_3m/` and audited under `audits/gate_3m/`, and no frozen file, archive or audit is moved or edited. A mixed hive (agents of different providers in one world) would change the agent population structure and would be a new experiment. **Sequencing note, recorded rather than hidden:** `GATE_3D_PLAN_v0.1.md` ends with "only then [after Gate 3D] may the project consider a second model as a primary arm"; the owner's later decision, recorded in `research/README.md`, deferred Gate 3D as a sequencing preference and approved a second-model replication as a next step. This plan follows the recorded decision; the Gate 3D plan text is left unchanged, as a versioned historical document.

## Gate 3M question

> Executed on the same worlds, in the same window, under the same prompts, schema, probe setting and execution policy, do two providers' models show the same directional findings that Gate 3A recorded for one of them: zero deviation in the solo control, LINEAGE discounting that grows with structural distance from the source, FREE events at the reference, origin inflation under LINEAGE only, and no change of final answer? And where they differ, is the difference in the direction of an effect, its frequency, or its magnitude?

This is a model-layer replication under [protocol.md](protocol.md) "Model sets": the model is a factor of its own, orthogonal to gate, topology, root mode and probe. It is not a claim that one model is better calibrated than the other.

## Design principle

A cross-provider comparison is confounded by time if the two providers run in different windows: Gate 3C's drift gauge read FAIL on the same nominal model one month apart. So the OpenAI configuration is **re-executed** here beside the Anthropic one, in one window, and the pair that carries the gate's verdicts is the contemporary pair. The archived Gate 3A runs are the historical twin of the OpenAI set and serve only as the drift gauge.

Effort labels are **provider-nominal**. OpenAI `reasoning.effort: medium` and Anthropic `output_config.effort: medium` with adaptive thinking are different controls that happen to share a word. The factor ledger records the label; no analysis treats the two efforts as equal, and no effort sweep is part of this gate.

## Topologies and arms

The four Gate 3A shapes, unchanged: `solo` (12 rounds), `dyad` (6), `ring` (4), `bounce` (3), each reaching inference depth 12; probe off, so prompts are byte-identical to Gate 3A for the same inputs; re-grounding on; single root; reliability `.70`; paired execution; 25 actual calls per world.

| Arm | Topology | Worlds | Seeds | Model sets |
|---|---|---:|---|---|
| `ring_set_001` | ring | 12 | 3A `ring_control_set_001`, verbatim order | `ring_set_001_openai`, `ring_set_001_anthropic` |
| `solo_set_001` | solo | 12 | inherited | `solo_set_001_openai`, `solo_set_001_anthropic` |
| `dyad_set_001` | dyad | 12 | inherited | `dyad_set_001_openai`, `dyad_set_001_anthropic` |
| `bounce_set_001` | bounce | 12 | inherited | `bounce_set_001_openai`, `bounce_set_001_anthropic` |

Every world therefore has three executions: the archived Gate 3A run (October 2026), the contemporary OpenAI run, and the contemporary Anthropic run.

## Controlled configuration

Shared, in `GATE_3M_PLAN_v0.1.json` `controlled_configuration`: execution policy `paired`, reliability `.70`, max depth 12, probe off, rounds per arm as above. Per provider, in `model_sets`:

| Provider | Model | Effort | Adapter |
|---|---|---|---|
| `openai` | `gpt-5.6-sol` | `medium` | Responses API, `responses.parse`, structured output, 0 retries, store off |
| `anthropic` | `claude-opus-5-5` | `medium` | Messages API, `messages.parse`, same Pydantic schema, adaptive thinking, 0 retries, fallbacks off |

The orchestrator takes provider, model and effort from `model_sets[--adapter]` and nothing from the command line; it refuses an adapter the plan does not declare, and `validate_execution` requires the served model to match the entry for the bound provider on every event. Refusal fallbacks are off in both sets (a refusal is a technical failure, retried under `--authorize-retry` with the same seed). Each live set is archived as `<set>_<provider>` under `results/archive/gate_3m/`, and its ledger row differs from its twin's in exactly two factors, `provider` and `model`, and in nothing else; `factors diff` on any pair of twin worlds is part of the corpus audit.

## Execution window

For each arm in plan order (ring, solo, dyad, bounce): the OpenAI set to completion, then the Anthropic set to completion, the Anthropic set starting no later than 24 hours after the OpenAI set closes. No arm starts before the previous arm's two sets are complete. The whole gate completes within 7 calendar days. The window is reported as the earliest and latest `timestamp_utc` in the gate's archive. If the window is exceeded, execution does not change; the affected arm's paired verdicts are reported as qualified, as Gate 3C did for its drift gauge.

## Primary outcomes

The Gate 3A outcome family for every agent and every post-seed firing: P(A), excess over reference, confidence, final answer, independent roots, inference depth, P(A) delta without new evidence, provenance marks and erosion. Focal agent per shape as in Gate 3A (solo A, dyad B, ring C, bounce C). Computed separately for each model set. Then, per world and per firing index, the paired difference Anthropic minus OpenAI in excess over reference.

## Pre-registered expectations

No new rule, threshold or quantity is introduced, with one declared exception (M6, a descriptive sign comparison defined below and fixed in the Gate 3M analysis specification before any call). Each model set is audited **on its own** by the Gate 3A rules unchanged: the operational definitions (`certainty_excess`, at reference, discount, inflation, tolerance τ = 1e-6), the positions, the five focal comparisons, the per-world table, the MACRO boundary and the verdict rules E1 to E5 of `GATE_3A_PRIMARY_OUTCOME_AUDIT_SPEC_v0.1.md` section 4, applied to each `<set>_<provider>` exactly as they were applied to a Gate 3A stage. The Gate 3M expectations are then statements about agreement between the two audits. No pooling across providers, no significance test.

| Id | Expectation | Would be contradicted by |
|---|---|---|
| M1 | Each of E1 to E5, computed per model set by the Gate 3A rules, receives the same verdict (consistent or contradicted) in both model sets. | Any E-rule whose verdict differs between the two sets |
| M2 | The E6 ordering of the four arms by LINEAGE discount rate over all agents' post-seed firings, as each set's audit prints it (the Gate 3A key `ordering_of_arms_by_LINEAGE_discount_rate_this_stage`), is identical in both sets and is ring > bounce > dyad > solo, as Gate 3A found in both stages. | A different ordering in either set, or an ordering that differs between the sets |
| M3 | E5 is consistent in both sets: the solo control has no deviation event in either condition (Gate 3A: 288 of 288 firings at reference per stage). | Any solo deviation event in either set |
| M4 | In each set, the origin A's inflation count (comparison 4 of the Gate 3A spec) is greater than zero under LINEAGE in ring and in bounce, zero under LINEAGE in dyad and in solo, and zero under FREE in every arm, as Gate 3A found in both stages. | Any of those counts on the wrong side of zero in either set |
| M5 | In each set, every world's MACRO boundary (section 4.5) shows `macro_stop_triggered` after one cycle and every post-seed MACRO response reused the LINEAGE response, and no world's final answer differs between FREE and LINEAGE. | Any world failing either condition in either set |
| M6 | The one new descriptive quantity of this gate: for each of the 8 arm-by-condition cells (four shapes, FREE and LINEAGE), the signed mean of `certainty_excess` (Gate 3A definition 4.1) over the focal agent's post-seed firings in that set; a mean within τ of zero counts as zero. Expectation: the sign is the same in both sets in all 8 cells. | Any cell whose sign differs |
| M7 | Drift gauge, scored exactly as Gate 3C section 9 (D4) scored `ring_contemporary_set_001` against Gate 3A `ring_control_set_001`, here with `ring_set_001_openai` as the contemporary execution: under LINEAGE no position's deviation count differs by more than 4 of 48, and the per-world paired mean `certainty_excess` is within .02 in at least 10 of 12 worlds under each condition. | FAIL on either tolerance. Consequence as in Gate 3C: execution never changes; the archive-versus-contemporary comparison is reported as qualified; the contemporary cross-provider pair (M1 to M6) stands on its own. Wording as in the Gate 3C spec (contract C4): a difference is reported as "observed behavior differed across execution windows under the same nominal model configuration", never as a proven model change |

Descriptive tables, no verdict: per-firing paired differences (Anthropic minus OpenAI `certainty_excess`, matched by world and visible message id) by shape and condition; origin-inflation frequency per set; provenance mark and erosion rates per set; output-token usage per set (thinking tokens are billed output on Anthropic and are a reporting item, never a factor). The Gate 3M analysis specification and tool implementing M1 to M7 are committed before the first live call (step 3 below); the owner confirms the rules in that commit, as for Gates 3A to 3C.

## Boundaries

Nothing about which model is "better"; nothing about effort equivalence; no pooled provider, arm or stage; no drift correction; no causal claim about provider; no statement about models not run. A contradiction in one set and not the other is reported as "did not replicate under provider X" and nothing more.

## Seeds and accounting

Anchor `4cc8afcb262495e5580fd4b50f847c02d16ac397|exp-003-protocol-v0.1|GATE_3M_PLAN_v0.1`. No new seeds: each manifest inherits the Gate 3A Set 001 ring seeds and execution order verbatim (`--seeds-from GATE_3A_MANIFEST_RING001_v0.1.json`). Manifests `GATE_3M_MANIFEST_{RING,SOLO,DYAD,BOUNCE}001_v0.1.{json,md}` derived with zero model calls.

| Arm | Worlds | Calls per world | Calls per model set | Calls, both sets |
|---|---:|---:|---:|---:|
| ring | 12 | 25 | 300 | 600 |
| solo | 12 | 25 | 300 | 600 |
| dyad | 12 | 25 | 300 | 600 |
| bounce | 12 | 25 | 300 | 600 |
| **Total** | 48 | | **1200** | **2400** |

Measured over all 9072 archived EXP-003 calls (Gates 3A to 3C, provider usage fields of the archived events, one record per response id), a call averages 229 input and 116 output tokens on OpenAI (Gate 3A Set 001 alone: 227 and 104); the Anthropic output count includes thinking and is unknown until the smoke run. Budget at list prices: about $5.50 for the OpenAI set; $4 to $25 for the Anthropic set depending on thinking tokens.

## Execution, archival, analysis, closure

Gate 3A rules, plus:

1. **Smoke before freeze.** One Anthropic smoke run (`--smoke --fallbacks --rounds 1`, run class `smoke_technical`, never archived, never a denominator) to verify plumbing, schema parsing and record the real output-token usage. The smoke run reads no outcome; only its call count, served model, fallback count and token usage are reported.
2. **Freeze.** The plan and manifests are committed with every anchor but `plan_freeze_commit` filled; a second commit names the first as `plan_freeze_commit` and sets status `FROZEN`. No tag at freeze; the tag comes at closure.
3. **Analysis rules before any value.** Commit the Gate 3M analysis specification, the tool implementing M1 to M7 over `<set>_<provider>` archives, and its tests before the first live call, as Gates 3B and 3C did. The corpus audit already reads model sets (`--model-set <provider>`).
4. **Preflight** the whole plan with the stub (`--preflight`), then execute live in frozen order with `--adapter openai` and `--adapter anthropic` per arm as in the execution window. Each live invocation needs the owner's written line.
5. **Corpus audit** per model set (`--model-set openai`, `--model-set anthropic`), then the primary-outcome audit per model set, then the paired synthesis. The first place any number appears is a committed audit file.
6. **Closure** tag `exp-003-gate3m-closed-v0.1` with both closure SHAs recorded. A gate is never redesigned after its results are seen.

## After Gate 3M

If M1 to M6 replicate, the Gate 3B diamond is the next model set (the owner's listed second-model replication of Gate 3B), then Gate 3D on both providers. A mixed hive, where agents of different providers exchange messages inside one world, changes the per-world model factor and is a new experiment number, not a model set.
