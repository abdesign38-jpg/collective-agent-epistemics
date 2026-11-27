# EXP-003 Gate 3M package v11 for the coding agent: execution, spec amendment A1, audits and synthesis

Read this file first. This version replaces every earlier Gate 3M package; discard any older copy. Everything before execution is on `main`: the plan and manifests (`906033a`), the cleanup (`f127181`), the Anthropic smoke run (7 live calls, never archived, output mean 144 tokens, max 228, no fallback), the freeze (`09fe692`) and the analysis pre-registration (`2b1f3c7`). The current step is brief 05, execution, one model set of one arm per owner line; then brief 06, the audits and the synthesis. Progress at this version: `ring_set_001` is complete for both providers (`451a437`, `639c3fe`); brief 04b (spec amendment A1) is pending and must land before brief 06; the remaining execution lines are the three other arms.

## How this project works, and how this package returns to it

The owner's way, as in the October package: the coding agent works inside the repository's GitHub Codespace, with a shell; API keys reach it as environment variables (the repository's Codespaces secrets), never through the agent's chat; numbered briefs with literal success conditions; patches verified by the agent running the suite in the Codespace; commits straight to `main`. Three CI workflow files were added to `main` on 2026-11-26 as a workaround and have been removed again (`f127181`).

## Who you are, as these briefs assume

The coding agent connected to the repository's GitHub Codespace, running commands in its shell (`git`, `python`, `sha256sum`, `tr`, `grep`, `tail` are available there), committing and pushing to `main` with the owner's credentials, as briefs 01 to 05 did. `<py>` in every brief means `python` (the Codespace's interpreter; `python -V` prints 3.10 or newer); it is never typed literally. If the environment differs from this, stop and report before any step.

## Who decides what

- **You execute. You do not decide.** Every step in every brief has a literal success condition. If a step does not meet it, stop, do not try an alternative, and send the brief's report template filled in. "Close enough" is a stop.
- **The owner decides** anything that touches the science: whether the smoke test runs, whether the plan freezes, which gate runs, when, how many worlds, whether a failed world is retried, whether a verdict or a rule is accepted. These decisions arrive only as written owner instruction lines quoted in the briefs. Never infer one.
- **Nothing in a frozen file is ever edited**: every `GATE_3A_*`, `GATE_3B_*`, `GATE_3C_*`, `GATE_3D_*` file; `GATE_3M_PLAN_v0.1.{md,json}` beyond the scripted status edit in brief 03; the four committed Gate 3M manifests; anything under `results/archive/`; any `audits/` file already committed; the frozen runtime (`run.py`, `world_generator.py`, `lineage.py`, `metrics.py`, `models.py`, `prompting.py`, `provenance.py`, `topology.py`, `adapters/`, `prompts/`).
- **Patches are applied as given.** Verify the SHA-256 before applying; a mismatch is a stop. Never edit a patch, never hand-edit a file a patch touches, never resolve a conflict yourself.
- **No model call without an owner line.** Briefs 01c and 03 contain no live call at all. Brief 02 needs the line `RUN GATE 3M SMOKE` and makes 7 calls, technical class, never archived.
- **Never read outcomes.** Do not open, print, quote or summarize `events.jsonl`, `summary.csv`, or any audit output beyond the lines a brief tells you to report. Brief 02's token summary reads only the usage and model fields of the smoke run's events and prints only counts.
- **Report verbatim.** Commands and outputs in reports are copied, not paraphrased.
- **API keys are never printed, logged, committed or pasted into a chat.** They reach the agent only as environment variables of its shell: `OPENAI_API_KEY` and `ANTHROPIC_API_KEY`, provided by the repository's Codespaces secrets, or, if a secret is not present in the agent's shell, by sourcing the Git-ignored `collective-agent-epistemics/.env` file the owner maintains (see Environment). The agent never reads, prints or stages that file.

## Order of use

| # | Brief | What it does | Needs an owner line? | Model calls | Then |
|---|---|---|---|---|---|
| 05 | `05-GATE-3M-EXECUTION-BRIEF.md` | Execute one model set of one arm per owner line, in frozen order (per arm: `openai` set, then `anthropic` set within 24 h), capped at `N` worlds per invocation; commit each set's archive; run and commit each provider's corpus audit when its four sets are complete. Needs Python with the SDKs and the provider's key in the shell. | **Yes**, each invocation: `RUN GATE 3M <set_id> <provider> N=<integer>` (optionally `RETRY <id>`) | Yes, paid: 1200 per model set, about $6 OpenAI and $6 to $7 Anthropic in total | Stop and report after each invocation |
| 04b | `04b-GATE-3M-SPEC-AMENDMENT-A1-BRIEF.md` | Apply patch 023: analysis-spec amendment A1 (the ledger's treatment of the provider-suffixed archive set name) and the matching tool and test correction. Found on the first real twin pair before any value was read. One commit on `main`; must land before brief 06; may run before or between brief 05 invocations. | No | None | Stop and report |
| 06 | `06-GATE-3M-AUDIT-SYNTHESIS-BRIEF.md` | After both corpus audits PASS: the two per-model-set primary-outcome audits, then the synthesis (M1 to M7, window, ledger, drift gauge), each committed without being read. | **Yes**: `AUDIT GATE 3M` | None | Stop and report; closure is a later brief |
| 04 (done, `2b1f3c7`) | `04-GATE-3M-ANALYSIS-PREREG-BRIEF.md` | Apply patch 022 on `main`: the owner-confirmed analysis specification (M1 to M7), the audit and synthesis tool, its tests, five README lines. One commit, pushed to `main`, before any live call. Needs Python with the SDKs (the suite runs). | No (the owner confirmed M1 to M7 in writing on 2026-11-26) | None | Stop and report |
| 01c (done, `f127181`) | `01c-GATE-3M-CLEANUP-BRIEF.md` | Apply patch 021 on `main`: delete the three Gate 3M CI workflow files. One commit, pushed to `main`. Needs `git` only. | No | None | Stop and report |
| 02 (done) | `02-GATE-3M-SMOKE-BRIEF.md` | One Anthropic smoke run of the ring shape at one round: 7 calls, run class `smoke_technical`, never archived. Reports call count, served model, fallback count and token usage so the owner can size the budget. Needs Python with the SDKs and `ANTHROPIC_API_KEY` in the shell. | **Yes**: `RUN GATE 3M SMOKE` | 7, paid, cents | Stop and report |
| 03 (done, `09fe692`) | `03-GATE-3M-FREEZE-BRIEF.md` | Name the plan commit as `plan_freeze_commit`, flip the status to FROZEN, re-run the suite and the stub preflight. One commit on `main`. Needs Python with the SDKs. | **Yes**: `FREEZE GATE 3M` | None | Stop and report |

Run them strictly in this order and never start the next until the previous one's report says COMPLETED and the owner has answered. Brief 02 before brief 03 is deliberate: the smoke run checks the Anthropic plumbing and measures real token usage before the plan is frozen.

**Not in this package, by design.** Closure: the observations file in `research/observations/`, the index lines and the tag `exp-003-gate3m-closed-v0.1`. It comes as its own brief after the owner has read the committed synthesis. Nothing in briefs 05 and 06 interprets a result.

## Package contents

| File | SHA-256 | Used by | Purpose |
|---|---|---|---|
| `00-README-FIRST.md` | (this file) | you | This file |
| `01c-GATE-3M-CLEANUP-BRIEF.md` | (this package) | step 1 | Remove the three CI workflow files from `main` |
| `exp-003-patch-021-remove-gate3m-ci-workflows.patch` | `ce83081779f0919faf8dedd34c9b7be818ca4305f51d96f87ee10856da6db423` | brief 01c | deletes 3 files under `.github/workflows/`; touches nothing else |
| `02-GATE-3M-SMOKE-BRIEF.md` | (this package) | step 2 | Anthropic smoke run, only with the owner's line |
| `03-GATE-3M-FREEZE-BRIEF.md` | (this package) | step 3 | Status flip to FROZEN, only with the owner's line |
| `05-GATE-3M-EXECUTION-BRIEF.md` | (this package) | step 5 | Live execution, one model set of one arm per owner line |
| `04b-GATE-3M-SPEC-AMENDMENT-A1-BRIEF.md` | (this package) | step 4b | Spec amendment A1 and tool correction, before brief 06 |
| `exp-003-patch-023-gate3m-spec-amendment-a1.patch` | `e365ff86a7adb14b38c266c3d11271b3814faac0c03141604c0dabd653604042` | brief 04b | 3 files modified: spec, tool, test |
| `06-GATE-3M-AUDIT-SYNTHESIS-BRIEF.md` | (this package) | step 6 | Per-set audits and synthesis, committed unread |
| `04-GATE-3M-ANALYSIS-PREREG-BRIEF.md` | (this package) | step 4 | Analysis pre-registration commit |
| `exp-003-patch-022-gate3m-analysis-prereg.patch` | `b26403d06a1fbf5ab06de03419d84eae102d21baf59f126d242d239c9bfed2e8` | brief 04 | adds the spec, the tool and its tests; five README lines |
| `GATE_3M_PRIMARY_OUTCOME_AUDIT_SPEC_v0.1.md` | (reading copy) | the owner | The specification as patch 022 adds it |
| `GATE_3M_PLAN_v0.1.md` | (reading copy) | the owner | The plan as committed on `main`; the agent never copies it anywhere |

Patch 021 was verified to apply on a clean checkout of `main` at `fc865a67089a24d7f38b5311b630e9a6d2035c72` (the current head), leaving `pages.yml`, `research-integrity.yml` and `visualization-integrity.yml` in place, with the suite still passing (161 tests). Patch 022 was verified to apply on a fresh clone of GitHub `main` at `09fe692` (the freeze, the current head), with the suite passing afterwards (165 tests) and the tool exercised end to end on stub data.

## Environment

- **Python.** The Codespace provides `python` (3.10 or newer). Once per Codespace, from inside `collective-agent-epistemics/`: `python -m pip install -r requirements.txt` (`openai==3.16.2`, `anthropic>=1,<2`, `pydantic`). Brief 02 and brief 05 check the imports before anything else.
- **Packages.** Once, from inside `collective-agent-epistemics/`: `python -m pip install -r requirements.txt` (`openai==3.16.2`, `anthropic>=1,<2`, `pydantic`). Brief 02 checks the `anthropic` import before anything else.
- **The keys, briefs 02 and 05.** Normally they are present in the agent's shell as environment variables from the repository's Codespaces secrets (GitHub Settings, Codespaces, Secrets, each with this repository in its repository access; a Codespace must be stopped and started after a secret is added). If precondition 8 of brief 05 (or precondition 5 of brief 02) prints `missing`, the fallback is the Git-ignored file `collective-agent-epistemics/.env` (the repository's own convention, see `.env.example`), which the owner creates in the editor with `OPENAI_API_KEY=…` and `ANTHROPIC_API_KEY=…`; the agent then runs, in the same shell as the run and from inside `collective-agent-epistemics/`, `set -a; . ./.env; set +a` before the precondition check, and never prints, cats or stages the file. An Anthropic key is a Console key (console.anthropic.com, `sk-ant-api…`) from an organization with credits.
- **Line endings.** A checkout may convert files to CRLF and git converts them back on commit. Every hash the briefs compare is taken over the committed blob or over the file with carriage returns removed, never over the raw working file.
- **Code blocks inside numbered steps** are indented by three spaces in the raw Markdown; strip that indentation when copying. Every multi-line Python in this package is written as a single line so that this cannot break it.
- The patch is placed at the repository root (the directory containing the top-level `README.md` and `collective-agent-epistemics/`) and is never committed.
