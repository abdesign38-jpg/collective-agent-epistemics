# Brief 04b: commit analysis-spec amendment A1 and the tool correction (before brief 06)

Audience: the coding agent, on `main` at or after `639c3fe` (the Anthropic ring archive). Read `00-README-FIRST.md` before this file. No owner line is needed: this amends the analysis specification's wording of one rule and corrects the tool to match, found by the owner's assistant on the first real twin pair before any Gate 3M value was read. It must land **before brief 06** runs; execution (brief 05) may continue before or after it.

What and why: the pre-registered ledger rule (spec section 4.4) said twin worlds differ in exactly `provider` and `model`. On the real archive the ledger also lists `set`, because the orchestrator names each archive set `<planned set>_<provider>` by construction. Unamended, the synthesis would have failed the ledger on that naming artefact and blocked closure. Amendment A1 states the rule precisely (the `set` factor may differ only by the provider suffix; beyond it, exactly `provider` and `model`), the tool checks exactly that, and the stub test now records the suffixed set name so it reproduces the live archive. No archive, outcome or verdict is touched; no per-model-set audit has been run.

This brief makes **no real-model call**, reads **no outcome**, and writes nothing under `results/` or `audits/`. Steps 1 to 3 and 5 run from the repository root; step 4 from inside `collective-agent-epistemics/`.

## Steps

1. Be on current `main`, clean, with no primary-outcome output yet.
   ```bash
   git fetch origin && git checkout main && git pull --ff-only origin main && git rev-parse HEAD && git status --short
   ls collective-agent-epistemics/experiments/EXP_003/audits/gate_3m/ 2>&1 | grep -c "PRIMARY_OUTCOME\|SYNTHESIS"
   ```
   Success: status prints nothing (or only root package files); the count prints `0`. If it prints more, stop: an audit has already been run and the owner must decide.

2. Verify the patch hash.
   ```bash
   sha256sum exp-003-patch-023-gate3m-spec-amendment-a1.patch
   ```
   Success: `e365ff86a7adb14b38c266c3d11271b3814faac0c03141604c0dabd653604042`. Any mismatch: stop.

3. Apply the patch.
   ```bash
   git apply --check exp-003-patch-023-gate3m-spec-amendment-a1.patch && git apply exp-003-patch-023-gate3m-spec-amendment-a1.patch && git status --short && git diff --stat | tail -1
   ```
   Success: exactly three ` M` lines, `collective-agent-epistemics/experiments/EXP_003/GATE_3M_PRIMARY_OUTCOME_AUDIT_SPEC_v0.1.md`, `collective-agent-epistemics/experiments/EXP_003/tools/gate3m_primary_outcome_audit.py`, `collective-agent-epistemics/tests/test_exp003_gate3m_primary_outcome_audit.py` (plus `??` package files); the stat line is `3 files changed, 36 insertions(+), 7 deletions(-)`.

4. Run the suite.
   ```bash
   cd collective-agent-epistemics && <py> -m unittest discover -s tests 2>&1 >/dev/null | tail -3; cd ..
   ```
   Success: `Ran 165 tests` and `OK`.

5. Commit and push.
   ```bash
   git add collective-agent-epistemics/experiments/EXP_003/GATE_3M_PRIMARY_OUTCOME_AUDIT_SPEC_v0.1.md collective-agent-epistemics/experiments/EXP_003/tools/gate3m_primary_outcome_audit.py collective-agent-epistemics/tests/test_exp003_gate3m_primary_outcome_audit.py
   git status --short | grep -c '^M '
   git commit -m "EXP-003 Gate 3M: analysis spec amendment A1 (ledger set-name suffix) and tool correction, before any value is read" -m "The pre-registered ledger rule required twin worlds to differ in exactly provider and model; the archive set name carries the provider suffix by construction, so the real ledger lists set as well. Amendment A1 states the rule precisely (set may differ only by the provider suffix; beyond it, exactly provider and model); the tool checks that; the stub test now records the suffixed set name as the orchestrator does. Found on the first real twin pair; no per-model-set audit had been run and no outcome was read. No archive, plan, manifest or runtime file changed."
   git push origin main
   echo "push exit=$?"
   git rev-parse HEAD && git status --short
   ```
   Success: the count prints `3`; `push exit=0`; status prints nothing (or only root package files). Record the SHA: brief 06's precondition 4 expects it as the newest commit touching the specification.

6. Stop and report.

## Never

- Never run the audit tool, the orchestrator or anything with `--live` in this brief; never set an API key; never touch `results/` or `audits/`; never create or move a tag.

## Report back

```
Outcome: COMPLETED | STOPPED AT STEP <n>
main HEAD before (1): <sha> · audit outputs present: <count>
Patch 023 hash (2): MATCH | <value>
Apply (3): <three M lines> · <stat line>
Tests (4): <last two lines>
Commit (5): count <n> · push exit=<n> · <sha>
If stopped: the command and its full output, verbatim.
```
