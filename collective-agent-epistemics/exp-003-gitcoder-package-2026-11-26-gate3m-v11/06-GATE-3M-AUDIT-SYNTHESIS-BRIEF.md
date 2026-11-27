# Brief 06: Gate 3M primary-outcome audits and synthesis

Audience: the coding agent, on `main` after brief 05 has reported SET COMPLETE for all eight model sets and both corpus audits are committed with PASS. Read `00-README-FIRST.md` before this file. Use only when the owner has sent, in writing, the line `AUDIT GATE 3M`. Never infer it.

Purpose: run the pre-registered analysis (`GATE_3M_PRIMARY_OUTCOME_AUDIT_SPEC_v0.1.md`, committed at `2b1f3c7` before any value existed): one primary-outcome audit per model set, then the synthesis (M1 to M7, the execution window, the factor ledger, descriptive tables), and commit the outputs. The first time any Gate 3M number is seen by anyone is in those committed files. This brief makes **no real-model call**.

**Never read outcomes yourself.** The audit files contain outcomes by design; you commit them without opening, printing, quoting or summarizing them beyond the single first line each command prints. The owner reads the committed files.

## Conventions

Commands run from inside `collective-agent-epistemics/`. `<py>` as defined in `00-README-FIRST.md`. Every step ends with a success condition; the first unmet condition is a stop: report the command and its full output, verbatim.

## Preconditions (stop and report the first that fails)

1. `git fetch origin && git checkout main && git pull --ff-only origin main && git status --short` prints nothing (or only root package files).
2. Both corpus audits committed and PASS:
   ```bash
   for P in OPENAI ANTHROPIC; do <py> -c "import json; r=json.load(open('experiments/EXP_003/audits/gate_3m/EXP_003_GATE_3M_SET_001_${P}_CORPUS_AUDIT_v0.1.json')); print(r['model_set'], r['status'], r['totals']['complete_worlds'], r['totals']['actual_calls'])"; done
   git status --short experiments/EXP_003/audits/
   ```
   Success: `openai PASS 48 1200` and `anthropic PASS 48 1200`; the status prints nothing.
3. No primary-outcome output exists yet: `ls experiments/EXP_003/audits/gate_3m/ | grep -c "PRIMARY_OUTCOME\|SYNTHESIS"` prints `0`.
4. The pre-registration and its amendment are in place and the pre-registration precedes every archive commit:
   ```bash
   git log --format='%h %s' -2 -- experiments/EXP_003/GATE_3M_PRIMARY_OUTCOME_AUDIT_SPEC_v0.1.md
   git merge-base --is-ancestor 2b1f3c7 $(git log --format=%H --reverse -- experiments/EXP_003/results/archive/gate_3m/ | head -1) && echo ORDER OK
   ```
   Success: the first command prints two lines, the newest being the amendment commit from brief 04b (`… analysis spec amendment A1 …`) and the older `2b1f3c7 EXP-003 Gate 3M: pre-register the analysis …`; the second prints `ORDER OK`. If the amendment line is missing, stop: brief 04b has not landed and brief 06 may not run.
5. `<py> -m unittest discover -s tests 2>&1 >/dev/null | tail -3` ends with `OK` (expect `Ran 165 tests`).
6. You hold the owner's line `AUDIT GATE 3M`.

## Steps

1. Per-model-set audits, one command each, in this order. Report only the first printed line of each.
   ```bash
   <py> -m experiments.EXP_003.tools.gate3m_primary_outcome_audit --model-set openai 2>&1 | head -1
   <py> -m experiments.EXP_003.tools.gate3m_primary_outcome_audit --model-set anthropic 2>&1 | head -1
   ls experiments/EXP_003/audits/gate_3m/ | grep PRIMARY_OUTCOME
   ```
   Success: each first line begins `COMPLETE: model set <provider>, 48 worlds;` (a line beginning `COMPLETE WITH PROBLEMS` is a stop: report it, commit nothing); the listing shows four files, `…_SET_001_OPENAI_PRIMARY_OUTCOME_AUDIT_v0.1.{json,md}` and `…_SET_001_ANTHROPIC_PRIMARY_OUTCOME_AUDIT_v0.1.{json,md}`.
2. Commit the two per-model-set audits (four files), then push:
   ```bash
   git add experiments/EXP_003/audits/gate_3m/EXP_003_GATE_3M_SET_001_OPENAI_PRIMARY_OUTCOME_AUDIT_v0.1.json experiments/EXP_003/audits/gate_3m/EXP_003_GATE_3M_SET_001_OPENAI_PRIMARY_OUTCOME_AUDIT_v0.1.md experiments/EXP_003/audits/gate_3m/EXP_003_GATE_3M_SET_001_ANTHROPIC_PRIMARY_OUTCOME_AUDIT_v0.1.json experiments/EXP_003/audits/gate_3m/EXP_003_GATE_3M_SET_001_ANTHROPIC_PRIMARY_OUTCOME_AUDIT_v0.1.md
   git status --short | grep -c '^A '
   git commit -m "EXP-003 Gate 3M: primary-outcome audits, model sets openai and anthropic (Gate 3A rules unchanged)" -m "Pre-registered at 2b1f3c7 before any Gate 3M value existed. One record per model set, computed by tools/gate3m_primary_outcome_audit.py from the committed corpus audits; model sets are reported separately and never pooled. No file outside audits/gate_3m/ changed."
   git push origin main
   echo "push exit=$?"
   git rev-parse HEAD
   ```
   Success: the count prints `4`; `push exit=0`. Record the SHA.
3. Synthesis, one command. Report only its first printed line.
   ```bash
   <py> -m experiments.EXP_003.tools.gate3m_primary_outcome_audit --synthesis 2>&1 | head -1
   ls experiments/EXP_003/audits/gate_3m/ | grep SYNTHESIS
   ```
   Success: the first line begins `COMPLETE:` and ends with `closable True` or `closable False` (both are valid outcomes; report which); a line beginning `COMPLETE WITH PROBLEMS` is a stop: report it, commit nothing; the listing shows `EXP_003_GATE_3M_SYNTHESIS_v0.1.json` and `.md`.
4. Commit the synthesis, then push:
   ```bash
   git add experiments/EXP_003/audits/gate_3m/EXP_003_GATE_3M_SYNTHESIS_v0.1.json experiments/EXP_003/audits/gate_3m/EXP_003_GATE_3M_SYNTHESIS_v0.1.md
   git status --short | grep -c '^A '
   git commit -m "EXP-003 Gate 3M: synthesis v0.1 (M1 to M7, execution window, factor ledger, drift gauge)" -m "Computed by tools/gate3m_primary_outcome_audit.py --synthesis from the two committed per-model-set audits and corpus audits, by the rules pre-registered at 2b1f3c7. No pooling across providers, no significance test, no drift correction, no ranking of models. The closure rule is computed from the records."
   git push origin main
   echo "push exit=$?"
   git rev-parse HEAD && git status --short
   ```
   Success: the count prints `2`; `push exit=0`; status prints nothing (or only root package files).
5. Stop and report. Closure (the observations file, the index lines and the tag `exp-003-gate3m-closed-v0.1`) is a separate brief the owner sends after reading the committed synthesis.

## Never

- Never open, print, quote or summarize any audit or synthesis file beyond the first line each command prints.
- Never run anything with `--live`; never set an API key; never edit any file; never create or move a tag in this brief.
- Never re-run an audit after it has been committed; a problem is reported, not fixed.

## Report back

```
Outcome: COMPLETED | STOPPED AT STEP <n>
Owner instruction used: AUDIT GATE 3M
Corpus audits (precondition 2): <two lines>   Order check (4): ORDER OK | <output>
Per-set audits (1): <first line openai> · <first line anthropic>
Audits commit (2): count <n> · push exit=<n> · <sha>
Synthesis (3): <first line verbatim>
Synthesis commit (4): count <n> · push exit=<n> · <sha>
If stopped: the command and its full output, verbatim.
```
