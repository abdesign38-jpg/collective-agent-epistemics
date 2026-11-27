# Brief 07: close EXP-003 Gate 3M (observations record, index updates, checkpoint tag)

Audience: the coding agent, on `main` at `37fce1c78f2d204813d7f8caf201a12bffbf8427` (the Gate 3M synthesis). Read `00-README-FIRST.md` before this file. Use only when the owner has sent, in writing, the line `CLOSE GATE 3M`. Never infer it. That line is the owner's approval of the observations record carried by patch 024, reviewed in three rounds against the repository sources by the owner's collaborator.

Purpose: the last link of the chain for this gate. One commit adds the observations record to `research/observations/` and updates the four index files (project `README.md`, `research/README.md`, `experiments/EXP_003/README.md`, `NEXT_STEPS.md`); a second step places the annotated checkpoint tag `exp-003-gate3m-closed-v0.1` on that commit, as Gates 3A, 3B and 3C were closed. This brief makes **no real-model call**, reads **no archive**, and changes nothing under `experiments/EXP_003/` except the README's Gate 3M section and status line; no plan, manifest, audit, archive, tool or runtime file changes.

## Conventions

**Repository root** holds the top-level `README.md` and `collective-agent-epistemics/`. `<py>` as defined in `00-README-FIRST.md`. Steps 1 to 4 and 6 to 7 run from the repository root; step 5 from inside `collective-agent-epistemics/`. Every step ends with a success condition; the first unmet condition is a stop: report the command and its full output, verbatim. Never try an alternative. The patch path is `collective-agent-epistemics/exp-003-gitcoder-package-2026-11-26-gate3m-v11/exp-003-patch-024-gate3m-closure.patch`.

## Steps

1. Be on current `main`, clean, at the synthesis commit, with no tag yet.
   ```bash
   git fetch origin && git checkout main && git pull --ff-only origin main && git rev-parse HEAD && git status --short
   git tag --list 'exp-003-gate3m-*'
   ```
   Success: HEAD prints `37fce1c78f2d204813d7f8caf201a12bffbf8427`; status prints nothing (or only root package files); the tag listing prints nothing. If HEAD differs or a Gate 3M tag exists, stop and report.

2. Verify the patch hash.
   ```bash
   sha256sum collective-agent-epistemics/exp-003-gitcoder-package-2026-11-26-gate3m-v11/exp-003-patch-024-gate3m-closure.patch
   ```
   Success: `9c92cd1cd9f0640916f63287eada9594827d137ce54956cf2eef1b8da95f45f7`. Any mismatch: stop.

3. Apply the patch and verify its footprint.
   ```bash
   git apply --check collective-agent-epistemics/exp-003-gitcoder-package-2026-11-26-gate3m-v11/exp-003-patch-024-gate3m-closure.patch && git apply collective-agent-epistemics/exp-003-gitcoder-package-2026-11-26-gate3m-v11/exp-003-patch-024-gate3m-closure.patch && git status --short && git diff --stat | tail -1
   ```
   Success: exactly four ` M` lines (`collective-agent-epistemics/NEXT_STEPS.md`, `collective-agent-epistemics/README.md`, `collective-agent-epistemics/experiments/EXP_003/README.md`, `collective-agent-epistemics/research/README.md`) and exactly one `??` line (`collective-agent-epistemics/research/observations/EXP_003_gate_3m_observations_v0.1.md`), plus any `??` package files; the stat line is `4 files changed, 29 insertions(+), 31 deletions(-)` (the new file is not in `git diff` until staged).

4. Confirm nothing frozen or archived is touched.
   ```bash
   git status --short | grep -E "results/archive|audits/|GATE_3M_PLAN|GATE_3M_MANIFEST|tools/|adapters/|prompts/|run\.py" | wc -l
   ```
   Success: `0`.

5. Run the suite.
   ```bash
   cd collective-agent-epistemics && <py> -m unittest discover -s tests 2>&1 >/dev/null | tail -3; cd ..
   ```
   Success: `Ran 165 tests` and `OK`.

6. Closure commit and push.
   ```bash
   git add collective-agent-epistemics/research/observations/EXP_003_gate_3m_observations_v0.1.md collective-agent-epistemics/NEXT_STEPS.md collective-agent-epistemics/README.md collective-agent-epistemics/experiments/EXP_003/README.md collective-agent-epistemics/research/README.md
   git status --short | grep -c '^[AM] '
   git commit -m "EXP-003 Gate 3M closure: observations v0.1 and index updates" -m "Observation record written after the per-model-set audits (7b4150c) and the synthesis (37fce1c) were committed, by rules pre-registered at 2b1f3c7 and amended at e355a64 before any value existed, under the plan frozen at 09fe692; reviewed in three rounds against the repository sources and approved by the owner. Index lines in the project README, the research index, the EXP-003 README (Gate 3M section) and NEXT_STEPS. No plan, manifest, audit, archive, tool or runtime file changed. The three approved prospective directions are unchanged."
   git push origin main
   echo "push exit=$?"
   CLOSURE=$(git rev-parse HEAD) && echo "closure commit: $CLOSURE"
   ```
   Success: the count prints `5`; `push exit=0`. Record the SHA.

7. Annotated checkpoint tag on the closure commit, and push it.
   ```bash
   git tag -a exp-003-gate3m-closed-v0.1 -m "EXP-003 Gate 3M closed: second-provider model sets of the Gate 3A shapes (gpt-5.6-sol and claude-opus-5-5, one window), 96 worlds archived and audited, synthesis and observations v0.1 committed" "$CLOSURE"
   git push origin exp-003-gate3m-closed-v0.1
   echo "tag push exit=$?"
   git ls-remote --tags origin exp-003-gate3m-closed-v0.1
   git status --short
   ```
   Success: `tag push exit=0`; the remote listing shows the tag; status prints nothing (or only root package files).

8. Stop and report. Gate 3M is closed. Nothing further runs under this gate.

## Never

- Never edit the observations record or any index file by hand; the patch carries the approved text.
- Never run anything with `--live`; never set an API key; never touch `results/archive/`, `audits/`, the plan, the manifests, the tools or the frozen runtime.
- Never move, delete or re-point a tag; never force-push.

## Report back

```
Outcome: COMPLETED | STOPPED AT STEP <n>
Owner instruction used: CLOSE GATE 3M
main HEAD before (1): <sha> · existing Gate 3M tags: <none | list>
Patch 024 hash (2): MATCH | <value>
Apply (3): <status lines> · <stat line>   Frozen-path check (4): <count>
Tests (5): <last two lines>
Closure commit (6): count <n> · push exit=<n> · <sha>
Tag (7): tag push exit=<n> · <ls-remote line>
If stopped: the command and its full output, verbatim.
```
