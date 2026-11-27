# Brief 05: execute EXP-003 Gate 3M, one model set of one arm per owner line

Audience: the coding agent, on `main` at or after `2b1f3c7820573149cfa8207d1103260226d2768f` (the analysis pre-registration). Read `00-README-FIRST.md` before this file. Use only when the owner has sent, in writing, a line of exactly this form:

```
RUN GATE 3M <set_id> <provider> N=<integer>
```

where `<set_id>` is one of `ring_set_001`, `solo_set_001`, `dyad_set_001`, `bounce_set_001`, `<provider>` is `openai` or `anthropic`, and `N` caps how many new worlds this invocation may start. Optionally `… RETRY <canonical world id>` after a technical failure. Never infer any part of it.

This brief spends real money (OpenAI or Anthropic API calls, about $0.05 per OpenAI world and $0.13 per Anthropic world at the measured sizes) and produces scientific data. Follow it literally; every step states its success condition; stop at the first failure and report.

## What Gate 3M execution is

Four arms in frozen order, `ring_set_001`, `solo_set_001`, `dyad_set_001`, `bounce_set_001`, each a model set per provider: 12 worlds, 25 calls per world, archived as `results/archive/gate_3m/<set_id>_<provider>/`. The plan's window rule: for each arm, the `openai` set runs to completion first, then the `anthropic` set, starting no later than 24 hours after the `openai` set closes; no arm starts before the previous arm's two sets are both complete; the whole gate completes within 7 calendar days. The orchestrator takes provider, model and effort from the plan's `model_sets` entry for `--adapter` and nothing from the command line.

## Conventions

Commands run from inside `collective-agent-epistemics/`. `<py>` as defined in `00-README-FIRST.md`. The keys are never printed, logged or written to a file. Every step ends with a success condition; the first unmet condition is a stop: send the report with the command and its full output, verbatim, except that any line containing a key is replaced by `<redacted>`.

## Preconditions (stop and report the first that fails)

1. `git fetch origin && git checkout main && git pull --ff-only origin main && git status --short` prints nothing (or only root package files).
2. Plan frozen: `<py> -c "import json; p=json.load(open('experiments/EXP_003/GATE_3M_PLAN_v0.1.json')); print(p['status'], [k for k,v in p['anchors'].items() if not v], sorted(p['model_sets']))"` prints `FROZEN [] ['anthropic', 'openai']`.
3. Manifests committed and clean: `git ls-files experiments/EXP_003/GATE_3M_MANIFEST_*_v0.1.json | wc -l` prints `4`; `git status --short experiments/EXP_003/` prints nothing.
4. Analysis pre-registered before any call: `git log --oneline -1 -- experiments/EXP_003/GATE_3M_PRIMARY_OUTCOME_AUDIT_SPEC_v0.1.md experiments/EXP_003/tools/gate3m_primary_outcome_audit.py` prints one commit line (`2b1f3c7 …`). If it prints nothing, stop: no Gate 3M call may be made.
5. Ordering (from the owner's line): `<py> -m experiments.EXP_003.gate_orchestrator --plan experiments/EXP_003/GATE_3M_PLAN_v0.1.json --status` prints a JSON report; keep it. Required state before this invocation: if `<provider>` is `anthropic`, the entry `<set_id>_openai` must be `closable: true`; if `<set_id>` is not `ring_set_001`, both entries of the previous arm in plan order must be `closable: true`. On the very first invocation (`ring_set_001 openai`) every entry is `pending`. Any other state: stop and report; the owner decides.
6. `git tag --list exp-003-protocol-v0.1` prints the tag.
7. `<py> -m unittest discover -s tests 2>&1 >/dev/null | tail -3` ends with `OK` (expect `Ran 165 tests`).
8. The key for this provider is set, never printed. If the first command prints `missing` and the owner's `.env` file exists, run `set -a; . ./.env; set +a` in this same shell (never print or stage that file) and check again: `<py> -c "import os; k='OPENAI_API_KEY' if '<provider>'=='openai' else 'ANTHROPIC_API_KEY'; print(k, 'set' if os.getenv(k) else 'missing')"` prints `… set`.
9. You hold the owner's instruction line. Record `<set_id>`, `<provider>`, `N`, and any `RETRY <id>`.

## Steps

1. Preflight (no calls), once per invocation:
   ```bash
   <py> -m experiments.EXP_003.gate_orchestrator --plan experiments/EXP_003/GATE_3M_PLAN_v0.1.json --preflight --stage set_001 2>&1 | grep -v "order=" | tail -4
   ```
   Success: four `[…] 12 worlds` lines, no `GateIntegrityError`.
2. Record the start time: `date -u +%Y-%m-%dT%H:%M:%SZ`. Keep it for the report (the window is checked from archive timestamps; this is for your log).
3. Execute, capped at `N` new worlds, frozen order, this arm and provider only:
   ```bash
   <py> -m experiments.EXP_003.gate_orchestrator --plan experiments/EXP_003/GATE_3M_PLAN_v0.1.json --arm <set_id> --adapter <provider> --live --max-worlds N
   ```
   Outcomes:
   - A line `--max-worlds N reached; pausing before <id>…` is expected when `N` is below the remaining worlds: PAUSED AT CAP.
   - Exit 0 with no pause line: the set's 12 worlds are complete.
   - `GateIntegrityError` containing `technical failure during attempt_…`: stop, commit what was archived (step 5), report the world's `failure_metadata.json` verbatim (it names the exception and the cause chain; a key never appears in it), and wait for a `RETRY <id>` line. Add `--authorize-retry` only when the owner's line carries `RETRY <id>` and the status shows exactly that one world `failed`.
   - Any other `GateIntegrityError` (anchors, committed-plan check, runtime drift, manifest mismatch): nothing was spent; stop and report verbatim.
4. Status after:
   ```bash
   <py> -m experiments.EXP_003.gate_orchestrator --plan experiments/EXP_003/GATE_3M_PLAN_v0.1.json --status
   ```
   Keep the JSON; report the entry for `<set_id>_<provider>` (planned, complete, failed, pending, closable).
5. Commit the archive, this set only:
   ```bash
   git add experiments/EXP_003/results/archive/gate_3m/<set_id>_<provider>/
   git status --short
   ```
   Success: every staged path is under `experiments/EXP_003/results/archive/gate_3m/<set_id>_<provider>/`; nothing under any other set, `gate_3a/`, `gate_3b/`, `gate_3c/`, or outside `archive/` appears (`campaign_status.json` is Git-ignored). Commit message: `EXP-003 Gate 3M: archive <n> world(s) in <set_id>_<provider>` with the body `Immutable attempt records written by gate_orchestrator under results/archive/gate_3m/<set_id>_<provider>/. Frozen plan GATE_3M_PLAN_v0.1.json; model set <provider>; no plan, manifest, tool or runtime file changed.` Then:
   ```bash
   git push origin main
   echo "push exit=$?"
   git rev-parse HEAD
   ```
   Success: `push exit=0`. Record the SHA.
6. When the status shows all four `<set>_<provider>` entries of one provider `closable: true` (that provider's model set is complete for every arm), run that model set's corpus audit and commit it. Run it only then, and only once per provider:
   ```bash
   <py> -m experiments.EXP_003.tools.corpus_audit --plan experiments/EXP_003/GATE_3M_PLAN_v0.1.json --stage set_001 --model-set <provider>
   ```
   Success: `PASS: 48/48 worlds complete, 1200 calls, <k> failure record(s)`, exit 0. Commit the two files `audits/gate_3m/EXP_003_GATE_3M_SET_001_<PROVIDER>_CORPUS_AUDIT_v0.1.{json,md}` with message `EXP-003 Gate 3M: corpus integrity audit PASS for model set <provider> (48/48 worlds, 1200 calls)`. Push; record the SHA. If `FAIL`: stop, report the problems, commit nothing.
7. Stop and report. Never start another set, arm or provider without a new owner line. Never run `tools/gate3m_primary_outcome_audit.py` in this brief: it runs only under brief 06, after both model sets are archived and have passed their corpus audits.

## Never

- Never pass `--smoke`, `--fallbacks`, `--model`, `--reasoning-effort`, `--archive-root`, or `--stage` to the live command; never run `run.py`.
- Never edit the plan, a manifest, or any file under `experiments/EXP_003/` during or after execution.
- Never open an `events.jsonl` or `summary.csv`; never run analysis, summaries or audits other than the corpus audit in step 6.
- Never touch `results/archive/gate_3a/`, `gate_3b/`, `gate_3c/` or any committed audit.
- Never delete a `failure_metadata.json` or an attempt directory.

## Report back

```
Outcome: PAUSED AT CAP | SET COMPLETE | STOPPED AT STEP <n>
Owner instruction used: RUN GATE 3M <set_id> <provider> N=<integer>[ RETRY <id>]
Status before (precondition 5), entry <set_id>_<provider>: <JSON entry verbatim>
Start time (2): <UTC>
Worlds executed this invocation: <canonical id -> archive path, one per line>
Status after (4), entry <set_id>_<provider>: <JSON entry verbatim>
Archive commit SHA (5): <sha>
Corpus audit (6): NOT RUN (model set not complete) | <first line verbatim> | commit <sha>
If a technical failure occurred: world id and the full failure_metadata.json, verbatim, key redacted.
```
