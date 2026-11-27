# Brief 02: Anthropic smoke run for Gate 3M (technical only, never archived)

Audience: the coding agent, on `main` after `01-GATE-3M-PLAN-BRIEF.md` reported COMPLETED. Read `00-README-FIRST.md` before this file. Use only when the owner has sent, in writing, a line of exactly this form: `RUN GATE 3M SMOKE` (or `RUN GATE 3M SMOKE NOFALLBACKS`, see step 3). Never infer it.

Purpose: the Anthropic adapter has never made a real call. This brief makes 7 calls on `claude-opus-5-5` at effort `medium` under run class `smoke_technical`, which the orchestrator cannot reach and which is never a scientific set, never archived and never a denominator. It checks that the request shape is accepted, that the structured output parses, which model is served, whether a refusal fallback fires, and how many output tokens a call costs (adaptive thinking is billed as output). The owner uses those numbers to size the budget before freezing the plan.

This brief spends real money: 7 calls, on the order of a few cents. It reads no outcome: the only quantities reported are counts, model names and token numbers.

## Conventions

Commands run from inside `collective-agent-epistemics/`. `<py>` is defined in `00-README-FIRST.md` (`python` in the Codespace); never typed literally. The key is never printed, logged or written to a file. Every step ends with a success condition; the first unmet condition is a stop: send the report with the command and its full output, verbatim, except that any line containing the key is replaced by `<redacted>`.

## Preconditions (stop and report the first that fails)

1. `git fetch origin && git checkout main && git pull --ff-only origin main && git status --short` prints nothing (or only root package files).
2. Brief 01 landed: `<py> -c "import json; p=json.load(open('experiments/EXP_003/GATE_3M_PLAN_v0.1.json')); print(p['status'], repr(p['anchors']['plan_freeze_commit']), p['model_sets']['anthropic']['model'])"` prints `DRAFT '' claude-opus-5-5`.
3. No Gate 3M archive exists: `ls experiments/EXP_003/results/archive/gate_3m 2>&1` prints `No such file or directory`.
4. `<py> -c "import anthropic; print(anthropic.__version__)"` prints a version `1.x`. If it prints `ModuleNotFoundError`, run `<py> -m pip install -r requirements.txt` once and repeat; if that fails, stop and report (the owner must fix the runner's package access, see the README).
5. `<py> -c "import os; print('set' if os.getenv('ANTHROPIC_API_KEY') else 'missing')"` prints `set`.
6. You hold the owner's instruction line. Record it.

## Steps

1. Clear any transient output from an earlier local run (these files are Git-ignored and never scientific):
   ```bash
   rm -f experiments/EXP_003/results/events.jsonl experiments/EXP_003/results/summary.csv experiments/EXP_003/results/run_metadata.json
   ```
   Success: exit 0.

2. Dry check that the harness refuses to call without `--live` (no network):
   ```bash
   <py> -m experiments.EXP_003.run --adapter anthropic --model claude-opus-5-5 --reasoning-effort medium --execution-policy paired --smoke --fallbacks --rounds 1 --topology ring --no-probe 2>&1 | tail -1
   ```
   Success: the last line is exactly `anthropic adapter requires --live; no network call made`. If the command instead produced results, stop and report: the guard is not behaving as documented.

3. The smoke run. With the line `RUN GATE 3M SMOKE`:
   ```bash
   <py> -m experiments.EXP_003.run --adapter anthropic --model claude-opus-5-5 --reasoning-effort medium --live --execution-policy paired --smoke --fallbacks --rounds 1 --topology ring --no-probe --seed 42 2>&1 | tail -3; echo "run exit=${PIPESTATUS[0]}"
   ```
   With the line `RUN GATE 3M SMOKE NOFALLBACKS`, the same command without `--fallbacks` (the owner chooses this only if the fallback beta is refused by the API; do not choose it yourself).
   Success: `run exit=0`, and the three tail lines are `Actual model calls: 7; reused responses: <n>`, a line beginning `SMOKE TEST: fallback-served events: <k>; served models: [...]` (printed for every `--smoke` run, with or without `--fallbacks`), and `Results: …`. `k` is reported, not judged: `0` is the expected value; a value above `0` is not a stop but goes in the report verbatim. A non-zero exit, a traceback, a `401`, a `400` naming a parameter, or a schema-validation message is a stop: report the full output (key redacted) and make no second attempt. (The `tail -3` keeps exactly the summary lines and drops the per-event table, which contains outcomes you must not read; if the three lines are not those, report them without reading further.)

4. Token and model summary. This single-line command reads only the provider metadata of the smoke run's events (usage, response id, served model, fallback flag, stop reason) and prints counts. It prints no answer, confidence, probability or message text.
   ```bash
   <py> -c "import json; ev=[json.loads(l) for l in open('experiments/EXP_003/results/events.jsonl') if l.strip()]; ms=[e.get('provider_metadata') or {} for e in ev]; rows=list({m['response_id']:m for m in ms if m.get('usage') and m.get('response_id')}.values()); ins=[r['usage']['input_tokens'] or 0 for r in rows]; outs=[r['usage']['output_tokens'] or 0 for r in rows]; print('calls',len(rows),'input_total',sum(ins),'output_total',sum(outs),'output_mean',round(sum(outs)/max(len(outs),1)),'output_max',max(outs or [0])); print('served_models',sorted({str(r.get('served_model') or r.get('returned_model')) for r in rows}),'fallback_ran',sum(1 for r in rows if r.get('fallback_ran')),'stop_reasons',sorted({str(r.get('stop_reason')) for r in rows}))"
   ```
   Success: `calls 7`; `served_models` is a one-element list whose element starts with `claude-opus-5-5`; `stop_reasons` is `['end_turn']`. Record both lines verbatim.

5. Confirm nothing was archived and nothing is staged:
   ```bash
   ls experiments/EXP_003/results/archive/ | grep -c gate_3m; git status --short
   ```
   Success: `0`, then nothing (or only root package files). The transient files under `results/` are Git-ignored and stay local.

6. Stop and report. Do not run a second smoke, a different shape, more rounds, or anything with the orchestrator.

## Never

- Never pass `--adapter openai` in this brief; never run the orchestrator; never pass `--archive-root`.
- Never change `--model`, `--reasoning-effort`, `--rounds`, `--topology` or `--seed` from the values above.
- Never open `events.jsonl` or `summary.csv` except through the step 4 command; never print any field other than those it prints.
- Never commit anything in this brief.

## Report back

```
Outcome: COMPLETED | STOPPED AT STEP <n>
Owner instruction used: RUN GATE 3M SMOKE | RUN GATE 3M SMOKE NOFALLBACKS
Guard check (2): <last line>
Smoke run (3): <the tail lines and the exit line, verbatim, key redacted>
Summary (4): <two lines, verbatim>
Archive / status (5): <count> · <status output or "clean">
If stopped: the command and its full output, verbatim, key redacted.
```

The owner reads `output_mean` and `output_max` against the OpenAI figures from the EXP-003 archive (116 output tokens per call over all 9072 archived calls; 104 over Gate 3A Set 001 alone) to size the Anthropic model set: 1200 calls at $4 per million input tokens and $20 per million output tokens on `claude-opus-5-5`.
