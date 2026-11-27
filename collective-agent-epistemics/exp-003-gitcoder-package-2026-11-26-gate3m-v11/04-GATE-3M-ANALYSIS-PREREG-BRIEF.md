# Brief 04: pre-register the Gate 3M analysis (spec, tool, tests) before any Gate 3M model call

Audience: the coding agent, on `main` at `09fe692` (the Gate 3M freeze). Read `00-README-FIRST.md` before this file. No owner line is needed: the owner confirmed the M1 to M7 rules in writing on 2026-11-26, and that confirmation is recorded in the specification this brief commits.

Purpose: commit the owner-confirmed analysis specification for Gate 3M together with the tool that implements it and that tool's tests, so that git history shows every verdict rule existed before any Gate 3M value did. This brief makes **no real-model call**, reads **no archive**, and writes nothing under `results/` or `audits/`.

Verified by the owner's assistant on a fresh clone of `main` at `09fe692`: the patch applies, the suite passes (165 tests; 161 before), and the tool runs end to end on deterministic-stub data through its command line (two per-model-set audits and the synthesis), refusing when a corpus audit or a per-set audit is missing.

## Conventions

**Repository root** holds the top-level `README.md` and `collective-agent-epistemics/`. `<py>` is defined in `00-README-FIRST.md` (`python` in the Codespace). Steps 1 to 3 and 6 run from the repository root; steps 4 and 5 from inside `collective-agent-epistemics/`. Every step ends with a success condition; the first unmet condition is a stop: send the report with the command and its full output, verbatim. Never try an alternative.

## What patch 022 contains

Added (3): `collective-agent-epistemics/experiments/EXP_003/GATE_3M_PRIMARY_OUTCOME_AUDIT_SPEC_v0.1.md` (the rules: per model set, the Gate 3A rules unchanged; across the two sets, M1 to M7, the execution window, the factor ledger, descriptive tables); `collective-agent-epistemics/experiments/EXP_003/tools/gate3m_primary_outcome_audit.py` (imports the Gate 3A functions and the Gate 3C drift gauge; re-implements nothing); `collective-agent-epistemics/tests/test_exp003_gate3m_primary_outcome_audit.py` (4 tests on stub data). Modified (1): `collective-agent-epistemics/experiments/EXP_003/README.md` (five lines: the three analysis commands under the Gate 3M section). Nothing under `results/`, `audits/`, the plan, the manifests or the frozen runtime.

---

## Steps

1. Be on current `main`, clean, frozen, with no Gate 3M data anywhere.
   ```bash
   git fetch origin && git checkout main && git pull --ff-only origin main && git rev-parse HEAD && git status --short
   <py> -c "import json;p=json.load(open('collective-agent-epistemics/experiments/EXP_003/GATE_3M_PLAN_v0.1.json'));print(p['status'], p['anchors']['plan_freeze_commit'])"
   ls collective-agent-epistemics/experiments/EXP_003/results/archive/gate_3m collective-agent-epistemics/experiments/EXP_003/audits/gate_3m 2>&1
   ```
   Success: HEAD prints `09fe692` followed by its full SHA; status prints nothing, or only `??` package files at the root; the second command prints `FROZEN 906033a6d50fea97b7a2ff715d88d5f2ea0ddd61`; the third prints two "No such file or directory" lines  and nothing else. If either directory exists, stop: a Gate 3M call has already been made, and the owner must decide.

2. Verify the patch hash.
   ```bash
   sha256sum exp-003-patch-022-gate3m-analysis-prereg.patch
   ```
   Success: `b26403d06a1fbf5ab06de03419d84eae102d21baf59f126d242d239c9bfed2e8`. Any other value: stop.

3. Apply the patch and verify the files.
   ```bash
   git apply --check exp-003-patch-022-gate3m-analysis-prereg.patch && git apply exp-003-patch-022-gate3m-analysis-prereg.patch && git status --short && git diff --stat | tail -1
   ```
   Success: status shows exactly one ` M` line (`collective-agent-epistemics/experiments/EXP_003/README.md`) and exactly these three `??` lines (plus any package files at the root):
   ```
   ?? collective-agent-epistemics/experiments/EXP_003/GATE_3M_PRIMARY_OUTCOME_AUDIT_SPEC_v0.1.md
   ?? collective-agent-epistemics/experiments/EXP_003/tools/gate3m_primary_outcome_audit.py
   ?? collective-agent-epistemics/tests/test_exp003_gate3m_primary_outcome_audit.py
   ```
   and the stat line is `1 file changed, 5 insertions(+)`.

4. Run the suite.
   ```bash
   cd collective-agent-epistemics
   <py> -m unittest discover -s tests 2>&1 >/dev/null | tail -3
   ```
   Success: `Ran 165 tests` and `OK`.

5. Confirm the tool refuses to run without a corpus audit (no archive exists, so nothing can be read). No call, no file written.
   ```bash
   <py> -m experiments.EXP_003.tools.gate3m_primary_outcome_audit --model-set openai --out-dir /tmp/g3m-prereg-check 2>&1 | tail -1
   <py> -m experiments.EXP_003.tools.gate3m_primary_outcome_audit --synthesis --out-dir /tmp/g3m-prereg-check 2>&1 | tail -1
   ls experiments/EXP_003/audits/gate_3m 2>&1
   cd ..
   ```
   Success: the first line begins `corpus audit record missing:`; the second begins `per-model-set audit missing:`; the listing prints "No such file or directory".

6. Commit and push.
   ```bash
   git add collective-agent-epistemics/experiments/EXP_003/GATE_3M_PRIMARY_OUTCOME_AUDIT_SPEC_v0.1.md collective-agent-epistemics/experiments/EXP_003/tools/gate3m_primary_outcome_audit.py collective-agent-epistemics/tests/test_exp003_gate3m_primary_outcome_audit.py collective-agent-epistemics/experiments/EXP_003/README.md
   git status --short | grep -c '^[AM] '
   git commit -m "EXP-003 Gate 3M: pre-register the analysis (spec v0.1, audit and synthesis tool, tests)" -m "Owner-confirmed rules, committed before any Gate 3M real-model call. Per model set, the Gate 3A primary-outcome rules are applied unchanged to the <set>_<provider> archives (functions imported from tools/primary_outcome_audit.py). Across the two model sets the synthesis assesses M1 to M7 (verdict agreement, the E6 ordering, the solo null, origin inflation pattern, MACRO and final-answer invariants, focal-agent sign agreement, and the Gate 3C drift gauge imported unchanged), the execution window, the factor ledger (twins differ in provider and model only) and descriptive tables. Model sets are never pooled. Tests on stub data only. Nothing under results/ or audits/; the plan, manifests and runtime are unchanged."
   git push origin main
   echo "push exit=$?"
   git rev-parse HEAD && git status --short
   ```
   Success: the count prints `4`; `push exit=0`; status prints nothing (or only root package files). Record the SHA: the execution brief will require this commit to precede the first live call.

7. Stop and report. Do not run anything with `--live`. Execution needs its own brief and the owner's line.

## Never

- Never run the orchestrator, `run.py`, or anything with `--live` or `--adapter openai` / `--adapter anthropic` in this brief; never set an API key here.
- Never edit any file the patch touches by hand; never touch `results/archive/`, `audits/`, the plan, the manifests or the frozen runtime.
- Never create or move a tag.

## Report back

```
Outcome: COMPLETED | STOPPED AT STEP <n>
main HEAD before (1): <sha> · plan: <status sha> · directories: <output>
Patch 022 hash (2): MATCH | <value>
Apply (3): <status lines> · <stat line>
Tests (4): <last two lines>
Refusals (5): <line 1> · <line 2> · <listing>
Commit (6): count <n> · push exit=<n> · <sha>
If stopped: the command and its full output, verbatim.
```
