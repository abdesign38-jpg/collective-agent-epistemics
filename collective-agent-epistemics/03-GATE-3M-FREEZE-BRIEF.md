# Brief 03: freeze Gate 3M (status flip only)

Audience: the coding agent, on `main` after `01-GATE-3M-PLAN-BRIEF.md` reported COMPLETED and the owner has read the brief 02 smoke report. Read `00-README-FIRST.md` before this file. Use only when the owner has sent, in writing, the line `FREEZE GATE 3M`. Never infer it.

The plan `GATE_3M_PLAN_v0.1.{md,json}` is **not edited** except for `plan_freeze_commit` and the status, by the one-line script below, exactly as Gates 3A to 3C were frozen. The anchors were filled in the plan commit of brief 01 (that commit is the anchor-fill commit); this brief names it. Arms, worlds, model sets, window rule, expectations and accounting stay as committed. No real-model call is made anywhere in this brief. Commands run from inside `collective-agent-epistemics/`. `<py>` is defined in `00-README-FIRST.md`.

## Preconditions (stop and report the first that fails)

1. `git fetch origin && git checkout main && git pull --ff-only origin main && git status --short` prints nothing (or only root package files).
2. Full history is present (step 1 below reads it): `git rev-parse --is-shallow-repository` prints `false`. If it prints `true`, run `git fetch --unshallow origin` once and repeat; if it still prints `true`, stop and report.
3. `<py> -c "import json; p=json.load(open('experiments/EXP_003/GATE_3M_PLAN_v0.1.json')); print(p['status'], repr(p['anchors']['plan_freeze_commit']), [k for k,v in p['anchors'].items() if not v])"` prints `DRAFT '' ['plan_freeze_commit']`.
4. The four manifests are committed and clean: `git ls-files experiments/EXP_003/GATE_3M_MANIFEST_*_v0.1.json | wc -l` prints `4`; `git status --short experiments/EXP_003/` prints nothing.
5. No Gate 3M archive exists: `ls experiments/EXP_003/results/archive/gate_3m 2>&1` prints `No such file or directory`.
6. `<py> -m unittest discover -s tests 2>&1 >/dev/null | tail -3` ends with `OK` (expect `Ran 161 tests`). If it reports `ModuleNotFoundError`, run `<py> -m pip install -r requirements.txt` once and repeat.
7. You hold the owner's line `FREEZE GATE 3M`.

## Steps

1. Identify the anchor-fill commit: the commit that added the plan file (the "plan commit" of brief 01 step 6, on `main` after the fast-forward).
   ```bash
   FREEZE=$(git log --diff-filter=A --format=%H -1 -- experiments/EXP_003/GATE_3M_PLAN_v0.1.json); echo "anchor-fill commit: $FREEZE"; echo -n "$FREEZE" | grep -cE '^[0-9a-f]{40}$'
   git show --no-patch --format=%s "$FREEZE"
   ```
   Success: a 40-character SHA, the count `1`, and the subject line `EXP-003 Gate 3M: model-set plan v0.1 (draft), four manifests, orchestrator and corpus-audit model-set support`. If the count is `0` or the subject differs, stop and report.

2. Status-flip, by one single-line script (single-quoted; the SHA is passed as its argument, never pasted into the text).
   ```bash
   <py> -c 'import json,sys; sha=sys.argv[1]; assert len(sha)==40 and all(c in "0123456789abcdef" for c in sha); path="experiments/EXP_003/GATE_3M_PLAN_v0.1.json"; p=json.load(open(path)); assert p["status"]=="DRAFT" and p["anchors"]["plan_freeze_commit"]==""; p["anchors"]["plan_freeze_commit"]=sha; p["status"]="FROZEN"; assert all(p["anchors"].values()); open(path,"w").write(json.dumps(p,indent=2)+"\n"); md="experiments/EXP_003/GATE_3M_PLAN_v0.1.md"; t=open(md).read(); old="**PLAN DRAFT / NOT FROZEN / NOT EXECUTED / NO REAL-MODEL CALLS MADE**"; new="**FROZEN.** Anchors filled in the plan commit `"+sha+"`, which this status flip names as `plan_freeze_commit`; JSON twin set to `FROZEN` in this commit. Gates 3A and 3C are closed (`exp-003-gate3a-closed-v0.1`, `exp-003-gate3c-closed-v0.1`). No Gate 3M real-model call had been made before this commit; the Anthropic smoke run (run class `smoke_technical`, 7 calls, never archived) preceded it and is recorded in the smoke report held by the owner, not in the repository."; assert t.count(old)==1; open(md,"w").write(t.replace(old,new)); print("status flipped to FROZEN naming", sha)' "$FREEZE"
   git show HEAD:experiments/EXP_003/GATE_3M_PLAN_v0.1.json | <py> -c "import json,sys; a=json.load(sys.stdin); b=json.load(open('experiments/EXP_003/GATE_3M_PLAN_v0.1.json')); [d.pop(k) for d in (a,b) for k in ('anchors','status')]; print('IDENTICAL APART FROM ANCHORS AND STATUS' if a==b else 'DIFFER')"
   git diff --stat | tail -1
   ```
   Success: `status flipped to FROZEN naming <the SHA>`; the comparison prints `IDENTICAL APART FROM ANCHORS AND STATUS`; the summary line reads `2 files changed, …` (the JSON is re-serialized by `json.dumps`, so a few list lines reflow besides the two changed values; the comparison line is what proves nothing else changed; the Markdown change is the one status line).

3. Suite and stub preflight on the frozen plan. No calls.
   ```bash
   <py> -m unittest discover -s tests 2>&1 >/dev/null | tail -3
   <py> -m experiments.EXP_003.gate_orchestrator --plan experiments/EXP_003/GATE_3M_PLAN_v0.1.json --preflight --stage set_001 2>&1 | grep -v "order=" | tail -4
   <py> -m experiments.EXP_003.gate_orchestrator --plan experiments/EXP_003/GATE_3M_PLAN_v0.1.json --status | <py> -c "import json,sys; r=json.load(sys.stdin); print(sorted(r['sets']))"
   ```
   Success: `Ran 161 tests`, `OK` (the plan test requires every anchor of a FROZEN plan to be filled, which now holds); four `[…] 12 worlds` lines with no `GateIntegrityError`; then the eight provider-set keys `['bounce_set_001_anthropic', 'bounce_set_001_openai', 'dyad_set_001_anthropic', 'dyad_set_001_openai', 'ring_set_001_anthropic', 'ring_set_001_openai', 'solo_set_001_anthropic', 'solo_set_001_openai']`.

4. Commit and push.
   ```bash
   git add experiments/EXP_003/GATE_3M_PLAN_v0.1.json experiments/EXP_003/GATE_3M_PLAN_v0.1.md
   git commit -m "EXP-003 Gate 3M: plan status FROZEN" -m "plan_freeze_commit names the plan commit that filled the anchors. The Markdown status block is updated to match; no other line of the plan changed. No Gate 3M real-model call has been made."
   git push origin main
   echo "push exit=$?"
   git rev-parse HEAD && git status --short
   ```
   Success: `push exit=0`; status prints nothing (or only root package files). The owner's `Research Integrity` workflow runs the suite on this push as it does on every push to `main`; the verification that matters is step 3, which you ran locally.

5. Confirm no Gate 3M archive directory exists (a live invocation, even one that starts no world, would create `results/archive/gate_3m/campaign_status.json`; none may exist before the execution brief):
   ```bash
   ls experiments/EXP_003/results/archive/ | grep -c gate_3m
   ```
   Success: `0`. If it prints `1`, stop and report; do not delete anything.

6. Stop and report. Execution and the analysis pre-registration are separate packages: nothing in this package runs with `--live` against the frozen plan.

## Never

- Never edit any line of `GATE_3M_PLAN_v0.1.{md,json}` other than `plan_freeze_commit` and the status block as scripted above.
- Never create or move a tag in this brief (the tag comes at closure).
- Never pass `--live` or `--adapter openai` / `--adapter anthropic` to the orchestrator in this brief, and never set an API key.
- Never touch `results/archive/`, any Gate 3A to 3D file, any manifest, or the frozen runtime.

## Report back

```
Outcome: COMPLETED | STOPPED AT STEP <n>
Owner instruction used: FREEZE GATE 3M
Anchor-fill commit (1): <sha> · <subject>
Status flip (2): <script line> · <comparison line> · <stat line>
Tests / preflight / status (3): <last two lines> · OK | <output> · <keys>
Status-flip commit (4): push exit=<n> · <sha>
Archive check (5): <count>
If stopped: the command and its full output, verbatim.
```
