# Brief 01c: remove the three Gate 3M CI workflow files from `main` (patch 021)

Audience: the coding agent, on `main` at `fc865a67089a24d7f38b5311b630e9a6d2035c72`. Read `00-README-FIRST.md` before this file.

Purpose: three workflow files were added to `main` on 2026-11-26 as a workaround for a runner without Python. The owner has decided to remove them and return to the project's way: verification by the agent running the suite locally, keys in the shell, commits to `main`. Patch 021 deletes exactly these three files and touches nothing else: `.github/workflows/exp003-gate3m-integrity.yml`, `.github/workflows/copilot-setup-steps.yml`, `.github/workflows/exp003-gate3m-smoke.yml`. The owner's three original workflows (`pages.yml`, `research-integrity.yml`, `visualization-integrity.yml`) stay.

No real-model call is made anywhere in this brief; Python is not needed. Every command runs from the **repository root**. Every step ends with a success condition; the first unmet condition is a stop: send the report with the command and its full output, verbatim. Never try an alternative.

## Steps

1. Be on current `main`, clean.
   ```bash
   git fetch origin && git checkout main && git pull --ff-only origin main && git rev-parse HEAD && git status --short
   ```
   Success: HEAD prints `fc865a67089a24d7f38b5311b630e9a6d2035c72`; status prints nothing, or only `??` lines for package files at the root. If HEAD differs, stop and report: the owner decides whether the patch still applies.

2. Verify the patch hash.
   ```bash
   sha256sum exp-003-patch-021-remove-gate3m-ci-workflows.patch
   ```
   Success: `ce83081779f0919faf8dedd34c9b7be818ca4305f51d96f87ee10856da6db423`. Any mismatch: stop.

3. Apply the patch and confirm it deleted exactly three files.
   ```bash
   git apply --check exp-003-patch-021-remove-gate3m-ci-workflows.patch && git apply exp-003-patch-021-remove-gate3m-ci-workflows.patch && git status --short && ls .github/workflows/
   ```
   Success: status shows exactly three ` D` lines, `.github/workflows/copilot-setup-steps.yml`, `.github/workflows/exp003-gate3m-integrity.yml`, `.github/workflows/exp003-gate3m-smoke.yml` (plus any `??` package files); the listing prints `pages.yml`, `research-integrity.yml`, `visualization-integrity.yml` and nothing else.

4. Commit and push to `main`.
   ```bash
   git add -A .github/workflows/
   git status --short | grep -c '^D '
   git commit -m "chore: remove the Gate 3M CI workflows" -m "The integrity, Copilot-setup and smoke workflows added on 2026-11-26 were a workaround for an agent runner without Python. Verification returns to the agent running the suite locally, as for Gates 3A to 3C; the smoke run and the freeze follow the briefs with keys in the shell. No plan, manifest, test, tool or runtime file changed; the three original workflows are unchanged."
   git push origin main
   echo "push exit=$?"
   git rev-parse HEAD && git status --short
   ```
   Success: the count prints `3`; `push exit=0`; status prints nothing (or only `??` package files).

5. Confirm nothing else moved.
   ```bash
   git diff --name-status fc865a67089a24d7f38b5311b630e9a6d2035c72 HEAD
   ```
   Success: exactly three `D` lines, the three workflow files, nothing else.

6. Stop and report. Do not run brief 02 without the owner's line.

## Never

- Never delete or edit any other file; never touch `results/archive/`, `audits/`, any plan, manifest or the frozen runtime.
- Never run anything with `--live`; never set an API key in this brief; never create or move a tag; never force-push.

## Report back

```
Outcome: COMPLETED | STOPPED AT STEP <n>
main HEAD before (1): <sha>
Patch 021 hash (2): MATCH | <value>
Apply (3): <the three D lines> · <workflow listing>
Commit (4): push exit=<n> · <sha>
Diff check (5): <three D lines>
If stopped: the command and its full output, verbatim.
```
