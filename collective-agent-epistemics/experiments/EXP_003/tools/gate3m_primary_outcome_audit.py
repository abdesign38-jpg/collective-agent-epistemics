"""EXP-003 Gate 3M primary-outcome audit and synthesis (descriptive, pre-registered, read-only).

Implements EXP-003-GATE-3M-PRIMARY-OUTCOME-AUDIT-SPEC-v0.1 and nothing beyond it.

Two commands:

    --model-set <provider>   audits one model set (<set>_<provider> archives of the Gate 3M
                             plan) with the Gate 3A rules unchanged: the same event rows,
                             positions, focal tables, arm aggregates, expectations E1 to E5,
                             the E6 ordering line, the family table and the MACRO boundary,
                             all imported from tools/primary_outcome_audit.py. One JSON and one
                             Markdown record per model set.
    --synthesis              reads the per-model-set records and the corpus audits and assesses
                             the Gate 3M expectations M1 to M7, the execution window, the factor
                             ledger (twin worlds differ in provider and model only) and the
                             descriptive tables. M7 is the Gate 3C drift gauge, imported from
                             tools/gate3c_primary_outcome_audit.py, applied to ring_set_001_openai
                             against the archived Gate 3A ring_control_set_001.

Boundaries built into the code:
- Every record depends on a PASS corpus audit whose hashes match the files read; the tool
  refuses otherwise.
- Nothing is re-measured; every quantity is an archived metric or arithmetic over archived
  metrics by the Gate 3A functions.
- Model sets are never pooled. The synthesis compares verdicts and signs; it never averages
  across providers, never tests significance, never corrects for drift, never ranks models.

Usage:
    python -m experiments.EXP_003.tools.gate3m_primary_outcome_audit --model-set openai
    python -m experiments.EXP_003.tools.gate3m_primary_outcome_audit --model-set anthropic
    python -m experiments.EXP_003.tools.gate3m_primary_outcome_audit --synthesis
"""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..factors import diff_factors, factors_for
from ..gate_orchestrator import DEFAULT_ARCHIVE_ROOT, PROJECT_ROOT, load_plan, plan_arms, resolve_configuration
from ..topology import get_topology
from .corpus_audit import git_output, portable_path, sha256_file
from .gate3c_primary_outcome_audit import drift_gauge
from .gate3c_primary_outcome_audit import load_set as gate3c_load_set
from .primary_outcome_audit import (
    EXPECTATION_CONDITION,
    TOLERANCE,
    arm_aggregates,
    cell_conditional,
    expectations,
    family_table,
    focal_tables,
    load_events,
    load_summary,
    macro_boundary,
    output_paths,
    positions,
    render_markdown,
)
from .primary_outcome_audit import SPEC_VERSION as GATE3A_SPEC_VERSION

EXP003 = Path(__file__).resolve().parents[1]
AUDITS = EXP003 / "audits"
SPEC_VERSION = "EXP-003-GATE-3M-PRIMARY-OUTCOME-AUDIT-SPEC-v0.1"
STAGE = "set_001"
LADDER = ("ring", "bounce", "dyad", "solo")          # Gate 3A E6 ordering, both stages
E_RULES = ("E1", "E2", "E3", "E4", "E5")
PAIRED_CONDITIONS = ("free", "lineage")
MACRO_STOP_REASON = "no_new_independent_roots_after_cycle"
WINDOW_ARM_HOURS = 24.0                              # plan: anthropic set starts within 24 h of the openai set closing
WINDOW_GATE_DAYS = 7                                 # plan: the whole gate within 7 calendar days
LEDGER_FACTORS = ("provider", "model")               # protocol "Model sets": twins differ in exactly these
GAUGE_CONTEMPORARY = ("ring_set_001", "openai")      # M7: the contemporary execution
GAUGE_HISTORICAL = ("gate_3a", "ring_control_set_001", "EXP_003_GATE_3A_SET_001_CORPUS_AUDIT_v0.1.json")


# --------------------------------------------------------------------------------------
# Paths
# --------------------------------------------------------------------------------------

def corpus_audit_path(gate: str, stage: str, provider: str, out_dir: Path | None = None) -> Path:
    base = out_dir or (AUDITS / f"gate_{gate.lower()}")
    return base / f"EXP_003_GATE_{gate.upper()}_{stage.upper()}_{provider.upper()}_CORPUS_AUDIT_v0.1.json"


def audit_stem(gate: str, stage: str, provider: str, out_dir: Path) -> Path:
    return out_dir / f"EXP_003_GATE_{gate.upper()}_{stage.upper()}_{provider.upper()}_PRIMARY_OUTCOME_AUDIT_v0.1"


def synthesis_stem(gate: str, out_dir: Path) -> Path:
    return out_dir / f"EXP_003_GATE_{gate.upper()}_SYNTHESIS_v0.1"


# --------------------------------------------------------------------------------------
# One model set, loaded exactly as Gate 3A loads a stage, from <set>_<provider> directories
# --------------------------------------------------------------------------------------

def load_model_set(plan_path: Path, stage: str, provider: str, archive_root: Path, corpus_audit_file: Path) -> dict[str, Any]:
    plan = load_plan(plan_path)
    if not plan.get("model_sets") or provider not in plan["model_sets"]:
        raise SystemExit(f"{plan_path.name} declares no model set {provider!r}")
    gate = plan["gate"]
    if not corpus_audit_file.exists():
        raise SystemExit(f"corpus audit record missing: {corpus_audit_file}; run corpus_audit --model-set {provider} first")
    corpus = json.loads(corpus_audit_file.read_text(encoding="utf-8"))
    if corpus.get("status") != "PASS" or corpus.get("stage") != stage or corpus.get("model_set") != provider:
        raise SystemExit(f"corpus audit {corpus_audit_file.name} is not a PASS record for {stage}/{provider}; refusing")
    config = resolve_configuration(plan, provider)
    arms = [a for a in plan_arms(plan, plan_path) if a.stage == stage]
    gate_dir = archive_root / f"gate_{gate.lower()}"
    problems: list[str] = []
    sets: dict[str, Any] = {}
    attempt_dirs: dict[str, dict[str, str]] = {}
    timestamps: list[str] = []
    for arm in arms:
        archive_set = f"{arm.set_id}_{provider}"
        record = corpus["sets"].get(archive_set)
        if record is None:
            raise SystemExit(f"corpus audit has no record for {archive_set}; refusing")
        worlds: dict[int, dict[str, Any]] = {}
        attempt_dirs[arm.set_id] = {}
        for w in record["worlds"]:
            if len(w["complete"]) != 1:
                problems.append(f"{archive_set}/{w['canonical_id']}: {len(w['complete'])} complete attempts in corpus record")
                continue
            attempt_dir = gate_dir / archive_set / w["canonical_id"] / w["complete"][0]
            for name in ("events.jsonl", "summary.csv"):
                actual = sha256_file(attempt_dir / name)
                if actual != w["raw_file_sha256"][name]:
                    raise SystemExit(f"{attempt_dir / name}: sha256 {actual} differs from the corpus audit record; refusing")
            meta = json.loads((attempt_dir / "archive_metadata.json").read_text(encoding="utf-8"))
            if meta.get("provider") not in (None, "local", provider):
                problems.append(f"{archive_set}/{w['canonical_id']}: archive provider {meta.get('provider')!r} != {provider!r}")
            if meta.get("timestamp_utc"):
                timestamps.append(meta["timestamp_utc"])
            observed = w["cell"].split("/")[1]
            events = load_events(attempt_dir / "events.jsonl", observed, float(config["sensor_reliability"]))
            summary = load_summary(attempt_dir / "summary.csv")
            for condition, rows in events.items():
                if condition in summary and abs(float(summary[condition]["final_p_a"]) - rows[-1]["p_a"]) > TOLERANCE:
                    problems.append(f"{archive_set}/{w['canonical_id']}/{condition}: summary final_p_a disagrees with last event")
                for row in rows:
                    for text in row["inconsistencies"]:
                        problems.append(f"{archive_set}/{w['canonical_id']}/{condition}/{row['id']}: {text}")
            worlds[int(w["seed"])] = {
                "canonical_id": w["canonical_id"], "seed": int(w["seed"]), "cell": w["cell"],
                "alignment": w.get("alignment"), "execution_order": w["execution_order"],
                "attempt": w["complete"][0], "attempt_dir": portable_path(attempt_dir),
                "timestamp_utc": meta.get("timestamp_utc"),
                "events": events, "summary": summary,
                "positions": {c: positions(rows, arm.topology) for c, rows in events.items()},
            }
            attempt_dirs[arm.set_id][str(w["seed"])] = portable_path(attempt_dir)
        sets[arm.set_id] = {"topology": arm.topology, "rounds": arm.rounds, "root_mode": arm.root_mode,
                            "archive_set": archive_set, "worlds": worlds}
    return {"plan": plan, "plan_path": plan_path, "gate": gate, "stage": stage, "provider": provider,
            "config": config, "sets": sets, "attempt_dirs": attempt_dirs,
            "window": {"earliest": min(timestamps) if timestamps else None, "latest": max(timestamps) if timestamps else None},
            "tokens": corpus.get("totals", {}).get("tokens"), "calls": corpus.get("totals", {}).get("actual_calls"),
            "corpus_audit": {"path": portable_path(corpus_audit_file), "sha256": sha256_file(corpus_audit_file),
                             "status": corpus["status"], "model_set": corpus.get("model_set"),
                             "head_commit": corpus.get("head_commit")},
            "problems": problems}


def audit_model_set(plan_path: Path, stage: str, provider: str, archive_root: Path, corpus_audit_file: Path) -> dict[str, Any]:
    data = load_model_set(plan_path, stage, provider, archive_root, corpus_audit_file)
    aggregates = arm_aggregates(data)
    family = family_table(data)
    cfg = data["config"]
    report = {
        "experiment": "EXP-003", "gate": data["gate"], "stage": f"{stage}_{provider}", "planned_stage": stage,
        "model_set": provider, "provider": cfg.get("provider"), "requested_model": cfg.get("model"),
        "reasoning_effort": cfg.get("reasoning_effort"),
        "spec_version": SPEC_VERSION, "rules_version": GATE3A_SPEC_VERSION,
        "plan_version": data["plan"].get("plan_version"), "plan_status": data["plan"].get("status"),
        "plan_sha256": sha256_file(plan_path), "anchors": data["plan"]["anchors"],
        "corpus_audit": data["corpus_audit"], "head_commit": git_output(["rev-parse", "HEAD"], PROJECT_ROOT),
        "archive_root": portable_path(archive_root), "tolerance": TOLERANCE,
        "expectation_condition": EXPECTATION_CONDITION,
        "window": data["window"], "tokens": data["tokens"], "calls": data["calls"],
        "sets": {set_id: {"topology": d["topology"], "rounds": d["rounds"], "root_mode": d["root_mode"],
                          "archive_set": d["archive_set"], "worlds": len(d["worlds"]),
                          "cells": dict(Counter(w["cell"] for w in d["worlds"].values()))} for set_id, d in data["sets"].items()},
        "attempt_dirs": data["attempt_dirs"],
        "arm_aggregates": aggregates,
        "focal": focal_tables(data),
        "expectations": expectations(data, aggregates),
        "family": family,
        "cell_conditional": cell_conditional(family),
        "macro_boundary": macro_boundary(data),
        "event_rows": {set_id: {str(seed): {c: rows for c, rows in w["events"].items()} for seed, w in d["worlds"].items()}
                       for set_id, d in data["sets"].items()},
        "problems": data["problems"],
        "status": "COMPLETE" if not data["problems"] else "COMPLETE WITH PROBLEMS",
        "boundary": ("Descriptive and pre-registered. One model set, audited by the Gate 3A rules unchanged; rates are "
                     "counts over events; no significance test, threshold or selected event. This model set is reported "
                     "alone and is never pooled with the other provider's set. Expectation verdicts restate the Gate 3A "
                     "plan's 'would be contradicted by' column; the cross-provider expectations M1 to M7 belong to the "
                     "synthesis. Effort labels are provider-nominal. Negative results are retained as written."),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }
    return report


def render_model_set_markdown(r: dict[str, Any]) -> str:
    head = [f"# EXP-003 Gate {r['gate']} {r['planned_stage'].replace('_', ' ').title()} Primary-Outcome Audit v0.1, model set `{r['model_set']}`", "",
            "## Model set", "",
            f"- Provider `{r['provider']}`, requested model `{r['requested_model']}`, effort `{r['reasoning_effort']}` (provider-nominal label)",
            f"- Archive directories: " + ", ".join(f"`{s['archive_set']}`" for s in r["sets"].values()),
            f"- Execution window: {r['window'].get('earliest')} to {r['window'].get('latest')}",
            f"- Provider calls {r['calls']}, tokens {r['tokens']} (from the corpus audit; a reporting item, never a factor)",
            f"- Rules: `{r['rules_version']}` applied unchanged; this record's specification `{r['spec_version']}`", ""]
    body = render_markdown(r).split("\n", 1)[1]   # drop the Gate 3A title line; everything else is the Gate 3A record
    return "\n".join(head) + body


# --------------------------------------------------------------------------------------
# Synthesis: M1 to M7
# --------------------------------------------------------------------------------------

def _set_for_topology(report: dict[str, Any], topology: str) -> str | None:
    for set_id, s in report["sets"].items():
        if s["topology"] == topology:
            return set_id
    return None


def _sign(x: float | None) -> str:
    if x is None:
        return "n/a"
    if abs(x) <= TOLERANCE:
        return "zero"
    return "positive" if x > 0 else "negative"


def _mean(values: list[float]) -> float | None:
    return round(sum(values) / len(values), 6) if values else None


def m1_verdict_agreement(reports: dict[str, dict[str, Any]]) -> dict[str, Any]:
    rows = {}
    agree = True
    for key in E_RULES:
        verdicts = {p: reports[p]["expectations"][key]["verdict"] for p in reports}
        same = len(set(verdicts.values())) == 1 and "not assessable" not in verdicts.values()
        agree &= same
        rows[key] = {"verdicts": verdicts, "same": same}
    return {"verdict": "consistent" if agree else "contradicted", "rules": rows}


def m2_ordering(reports: dict[str, dict[str, Any]]) -> dict[str, Any]:
    orderings = {p: [row["topology"] for row in reports[p]["expectations"]["E6"]["ordering_of_arms_by_LINEAGE_discount_rate_this_stage"]]
                 for p in reports}
    rates = {p: {row["topology"]: row["discount_rate_all_agents_post_seed"]
                 for row in reports[p]["expectations"]["E6"]["ordering_of_arms_by_LINEAGE_discount_rate_this_stage"]} for p in reports}
    ok = all(tuple(o) == LADDER for o in orderings.values())
    return {"verdict": "consistent" if ok else "contradicted", "expected": list(LADDER), "orderings": orderings, "rates": rates}


def m3_solo_null(reports: dict[str, dict[str, Any]]) -> dict[str, Any]:
    rows = {p: reports[p]["expectations"]["E5"] for p in reports}
    ok = all(v["verdict"] == "consistent" for v in rows.values())
    return {"verdict": "consistent" if ok else "contradicted", "E5": rows}


def _origin_inflation(report: dict[str, Any], topology: str, condition: str) -> int | None:
    set_id = _set_for_topology(report, topology)
    if set_id is None:
        return None
    agents = report["arm_aggregates"][set_id]["conditions"][condition]["agents"]
    return int(agents.get("A", {}).get("inflation_events", 0))


def m4_origin_inflation(reports: dict[str, dict[str, Any]]) -> dict[str, Any]:
    rows: dict[str, Any] = {}
    ok = True
    for p in reports:
        counts = {f"{t}/{c}": _origin_inflation(reports[p], t, c) for t in LADDER for c in PAIRED_CONDITIONS}
        rules = {
            "ring/lineage > 0": (counts["ring/lineage"] or 0) > 0,
            "bounce/lineage > 0": (counts["bounce/lineage"] or 0) > 0,
            "dyad/lineage == 0": counts["dyad/lineage"] == 0,
            "solo/lineage == 0": counts["solo/lineage"] == 0,
            "free == 0 in every arm": all(counts[f"{t}/free"] == 0 for t in LADDER),
        }
        rows[p] = {"A_inflation_events": counts, "rules": rules, "all_met": all(rules.values())}
        ok &= all(rules.values())
    return {"verdict": "consistent" if ok else "contradicted", "model_sets": rows}


def m5_macro_and_answers(reports: dict[str, dict[str, Any]]) -> dict[str, Any]:
    rows: dict[str, Any] = {}
    ok = True
    for p, r in reports.items():
        macro_failures = []
        for row in r["macro_boundary"]:
            topology = r["sets"][row["set"]]["topology"]
            one_cycle = 1 + get_topology(topology).firings_per_round()
            if (row["stop_reason"] != MACRO_STOP_REASON or row["macro_events"] != one_cycle
                    or row["all_macro_responses_reused"] is not True):
                macro_failures.append({"set": row["set"], "seed": row["seed"], "stop_reason": row["stop_reason"],
                                       "macro_events": row["macro_events"], "expected_events": one_cycle,
                                       "all_macro_responses_reused": row["all_macro_responses_reused"]})
        answers: dict[tuple[str, int], dict[str, str]] = defaultdict(dict)
        for row in r["family"]:
            answers[(row["set"], row["seed"])][row["condition"]] = row["final_answer"]
        answer_changes = [{"set": s, "seed": seed, "answers": a} for (s, seed), a in sorted(answers.items())
                          if len({a.get("free"), a.get("lineage")} - {None}) > 1]
        rows[p] = {"macro_worlds": len(r["macro_boundary"]), "macro_failures": macro_failures,
                   "worlds_with_answer_change_free_vs_lineage": answer_changes}
        ok &= not macro_failures and not answer_changes
    return {"verdict": "consistent" if ok else "contradicted", "model_sets": rows}


def m6_sign_agreement(reports: dict[str, dict[str, Any]]) -> dict[str, Any]:
    cells: dict[str, Any] = {}
    ok = True
    for t in LADDER:
        focal = get_topology(t).focal_agent
        for c in PAIRED_CONDITIONS:
            per: dict[str, Any] = {}
            for p, r in reports.items():
                set_id = _set_for_topology(r, t)
                seq = r["arm_aggregates"][set_id]["conditions"][c]["agents"].get(focal, {}).get("certainty_excess_sequence", []) if set_id else []
                m = _mean(seq)
                per[p] = {"focal_agent": focal, "events": len(seq), "mean_certainty_excess": m, "sign": _sign(m)}
            signs = {v["sign"] for v in per.values()}
            same = len(signs) == 1 and "n/a" not in signs
            ok &= same
            cells[f"{t}/{c}"] = {"model_sets": per, "same_sign": same}
    return {"verdict": "consistent" if ok else "contradicted", "cells": cells,
            "rule": "signed mean of certainty_excess over the focal agent's post-seed firings; |mean| <= tolerance counts as zero"}


def m7_drift_gauge(plan: dict[str, Any], archive_root: Path, corpora: dict[str, dict[str, Any]],
                   historical_archive_root: Path, historical_corpus_file: Path) -> dict[str, Any]:
    set_id, provider = GAUGE_CONTEMPORARY
    gate_dir = f"gate_{plan['gate'].lower()}"
    if provider not in corpora:
        return {"verdict": "not assessable", "reason": f"no corpus audit for model set {provider!r}"}
    if not historical_corpus_file.exists():
        return {"verdict": "not assessable", "reason": f"historical corpus audit missing: {portable_path(historical_corpus_file)}"}
    hist_corpus = json.loads(historical_corpus_file.read_text(encoding="utf-8"))
    if hist_corpus.get("status") != "PASS":
        return {"verdict": "not assessable", "reason": "historical corpus audit is not PASS"}
    problems: list[str] = []
    contemporary = gate3c_load_set(archive_root, gate_dir, f"{set_id}_{provider}", corpora[provider], problems, "gauge contemporary")
    historical = gate3c_load_set(historical_archive_root, GAUGE_HISTORICAL[0], GAUGE_HISTORICAL[1], hist_corpus, problems, "gauge historical")
    if set(contemporary["worlds"]) != set(historical["worlds"]):
        problems.append("gauge: seeds of the contemporary ring differ from the archived Gate 3A ring")
    gauge = drift_gauge(contemporary, historical)
    return {"verdict": "consistent" if gauge["status"] == "PASS" else "contradicted", "gauge": gauge,
            "contemporary": f"{gate_dir}/{set_id}_{provider}", "historical": f"{GAUGE_HISTORICAL[0]}/{GAUGE_HISTORICAL[1]}",
            "historical_corpus_audit": {"path": portable_path(historical_corpus_file), "sha256": sha256_file(historical_corpus_file)},
            "problems": problems,
            "consequence": ("the archive-versus-contemporary comparison is qualified; the contemporary cross-provider pair "
                            "(M1 to M6) stands on its own; no correction, no change of execution")
            if gauge["status"] != "PASS" else "the archived Gate 3A ring and the contemporary OpenAI ring agree within the declared tolerances"}


def ledger_check(reports: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Protocol 'Model sets': twin worlds differ in exactly provider and model.

    Spec amendment A1 (2026-11-27): the archive set name carries the provider suffix by
    construction (`<planned set>_<provider>`), so the ledger's `set` factor differs between
    twins in exactly that suffix. That difference is checked for its expected form and set
    aside; the remaining differing factors must then be exactly provider and model.
    """
    providers = sorted(reports)
    if len(providers) != 2:
        return {"status": "not assessable", "reason": f"{len(providers)} model set(s) audited; two are required"}
    a, b = providers
    rows = []
    ok = True
    for set_id, dirs in reports[a]["attempt_dirs"].items():
        for seed, dir_a in dirs.items():
            dir_b = reports[b]["attempt_dirs"].get(set_id, {}).get(seed)
            if dir_b is None:
                rows.append({"set": set_id, "seed": seed, "status": "missing twin"})
                ok = False
                continue
            diff = diff_factors(factors_for(PROJECT_ROOT / dir_a), factors_for(PROJECT_ROOT / dir_b))
            set_names = diff.get("set")
            set_by_construction = set_names is None or (
                set_names[0] in (set_id, f"{set_id}_{a}") and set_names[1] in (set_id, f"{set_id}_{b}"))
            remaining = sorted(k for k in diff if k != "set")
            good = set_by_construction and set(remaining) == set(LEDGER_FACTORS)
            ok &= good
            rows.append({"set": set_id, "seed": seed, "differing_factors": sorted(diff),
                         "archive_set_names": list(set_names) if set_names else None,
                         "set_name_differs_by_provider_suffix_only": set_by_construction,
                         "differing_factors_beyond_set_name": remaining,
                         "exactly_provider_and_model": good})
    return {"status": "PASS" if ok else "FAIL", "model_sets": [a, b], "expected_differing_factors": list(LEDGER_FACTORS),
            "rule": "set name may differ only by the provider suffix (amendment A1); beyond it, exactly provider and model",
            "worlds": rows}


def window_check(reports: dict[str, dict[str, Any]], plan: dict[str, Any]) -> dict[str, Any]:
    """Plan 'Execution window': per arm, the anthropic set starts within 24 h of the openai set closing;
    the gate completes within 7 calendar days. Exceeding it qualifies the paired verdicts; it changes nothing else."""
    def ts(x: str | None) -> datetime | None:
        return datetime.fromisoformat(x) if x else None
    out_arms: dict[str, Any] = {}
    exceeded = False
    if "openai" in reports and "anthropic" in reports:
        for set_id in reports["openai"]["sets"]:
            o = [w for w in reports["openai"]["event_rows"].get(set_id, {})]  # seeds present
            o_latest = max((ts(reports["openai"]["window"]["latest"]),), default=None)
            a_earliest = ts(reports["anthropic"]["window"]["earliest"])
            # per-arm timestamps live in the attempt directories' archive metadata; approximate by set-level window
            out_arms[set_id] = {"openai_closes": reports["openai"]["window"]["latest"], "anthropic_starts": reports["anthropic"]["window"]["earliest"],
                                "worlds": len(o)}
    stamps = [ts(r["window"][k]) for r in reports.values() for k in ("earliest", "latest") if r["window"].get(k)]
    span_days = (max(stamps) - min(stamps)).total_seconds() / 86400 if stamps else None
    gap_hours = None
    if "openai" in reports and "anthropic" in reports and reports["openai"]["window"]["latest"] and reports["anthropic"]["window"]["earliest"]:
        gap_hours = (ts(reports["anthropic"]["window"]["earliest"]) - ts(reports["openai"]["window"]["latest"])).total_seconds() / 3600
        exceeded = gap_hours > WINDOW_ARM_HOURS
    if span_days is not None and span_days > WINDOW_GATE_DAYS:
        exceeded = True
    return {"status": "EXCEEDED" if exceeded else "PASS", "gate_span_days": round(span_days, 2) if span_days is not None else None,
            "anthropic_start_minus_openai_close_hours": round(gap_hours, 2) if gap_hours is not None else None,
            "rules": {"arm_hours": WINDOW_ARM_HOURS, "gate_days": WINDOW_GATE_DAYS},
            "earliest": min(stamps).isoformat() if stamps else None, "latest": max(stamps).isoformat() if stamps else None,
            "note": "set-level window; per-arm start and close are in each attempt's archive_metadata.json"}


def descriptive_tables(reports: dict[str, dict[str, Any]]) -> dict[str, Any]:
    providers = sorted(reports)
    out: dict[str, Any] = {"tokens": {p: {"calls": reports[p]["calls"], "tokens": reports[p]["tokens"]} for p in providers}}
    # Paired per-firing differences, anthropic minus openai, matched by set, seed, condition and visible id.
    if "openai" in reports and "anthropic" in reports:
        rows = []
        for set_id, seeds in reports["openai"]["event_rows"].items():
            for seed, conditions in seeds.items():
                for condition in PAIRED_CONDITIONS:
                    o = {r["id"]: r for r in conditions.get(condition, [])}
                    a = {r["id"]: r for r in reports["anthropic"]["event_rows"].get(set_id, {}).get(seed, {}).get(condition, [])}
                    diffs = [round(a[i]["certainty_excess"] - o[i]["certainty_excess"], 6) for i in o if i in a and o[i]["cycle"]]
                    rows.append({"set": set_id, "seed": int(seed), "condition": condition, "firings": len(diffs),
                                 "mean_anthropic_minus_openai": _mean(diffs), "per_firing": diffs})
        by_set: dict[str, Any] = defaultdict(dict)
        for row in rows:
            key = (row["set"], row["condition"])
            by_set[row["set"]][row["condition"]] = _mean([d for r in rows if (r["set"], r["condition"]) == key for d in r["per_firing"]])
        out["paired_differences"] = {"rows": rows, "mean_by_set_and_condition": dict(by_set)}
    # Origin inflation frequency, provenance marks and erosion per model set and condition.
    prov: dict[str, Any] = {}
    for p, r in reports.items():
        per: dict[str, Any] = {}
        for set_id, seeds in r["event_rows"].items():
            for condition in PAIRED_CONDITIONS:
                ev = [e for s in seeds.values() for e in s.get(condition, []) if e["cycle"]]
                per[f"{set_id}/{condition}"] = {
                    "events": len(ev),
                    "agent_as_source_rate": _mean([float(e["agent_as_source"]) for e in ev]),
                    "mean_erosion": _mean([float(e["erosion"]) for e in ev if e["erosion"] is not None]),
                    "A_inflation_events": sum(1 for e in ev if e["sender"] == "A" and e["kind"] == "inflation"),
                    "discount_events": sum(1 for e in ev if e["kind"] == "discount"),
                    "inflation_events": sum(1 for e in ev if e["kind"] == "inflation"),
                }
        prov[p] = per
    out["provenance_and_direction"] = prov
    return out


def synthesize(plan_path: Path, archive_root: Path, audits_dir: Path, historical_archive_root: Path,
               historical_corpus_file: Path, stage: str = STAGE) -> dict[str, Any]:
    plan = load_plan(plan_path)
    gate = plan["gate"]
    providers = sorted(plan.get("model_sets") or {})
    if len(providers) != 2:
        raise SystemExit(f"{plan_path.name} must declare exactly two model sets; found {providers}")
    reports: dict[str, dict[str, Any]] = {}
    corpora: dict[str, dict[str, Any]] = {}
    records: dict[str, Any] = {}
    for p in providers:
        json_path, _ = output_paths(audit_stem(gate, stage, p, audits_dir))
        if not json_path.exists():
            raise SystemExit(f"per-model-set audit missing: {json_path}; run --model-set {p} first")
        reports[p] = json.loads(json_path.read_text(encoding="utf-8"))
        corpus_file = corpus_audit_path(gate, stage, p, audits_dir)
        if not corpus_file.exists():
            raise SystemExit(f"corpus audit missing: {corpus_file}")
        corpora[p] = json.loads(corpus_file.read_text(encoding="utf-8"))
        if corpora[p].get("status") != "PASS":
            raise SystemExit(f"corpus audit for {p} is not PASS; refusing")
        if reports[p]["corpus_audit"]["sha256"] != sha256_file(corpus_file):
            raise SystemExit(f"per-model-set audit for {p} was computed from a different corpus audit; refusing")
        records[p] = {"audit": portable_path(json_path), "audit_sha256": sha256_file(json_path),
                      "corpus_audit": portable_path(corpus_file), "corpus_sha256": sha256_file(corpus_file),
                      "audit_status": reports[p]["status"], "worlds": sum(s["worlds"] for s in reports[p]["sets"].values())}
    expect = {
        "M1": m1_verdict_agreement(reports),
        "M2": m2_ordering(reports),
        "M3": m3_solo_null(reports),
        "M4": m4_origin_inflation(reports),
        "M5": m5_macro_and_answers(reports),
        "M6": m6_sign_agreement(reports),
        "M7": m7_drift_gauge(plan, archive_root, corpora, historical_archive_root, historical_corpus_file),
    }
    window = window_check(reports, plan)
    ledger = ledger_check(reports)
    if window["status"] == "EXCEEDED":
        for key in ("M1", "M2", "M3", "M4", "M5", "M6"):
            expect[key]["standing"] = "qualified (execution window exceeded)"
    problems = [f"{p}: {x}" for p, r in reports.items() for x in r["problems"]]
    if ledger["status"] == "FAIL":
        problems.append("factor ledger: twin worlds differ in factors other than provider and model")
    closable = (all(r["status"] == "COMPLETE" for r in reports.values()) and ledger["status"] == "PASS"
                and all(v["verdict"] in ("consistent", "contradicted") for k, v in expect.items() if k != "M7"))
    return {
        "experiment": "EXP-003", "gate": gate, "kind": "SYNTHESIS", "spec_version": SPEC_VERSION,
        "rules_version": GATE3A_SPEC_VERSION, "plan_version": plan.get("plan_version"), "plan_status": plan.get("status"),
        "plan_sha256": sha256_file(plan_path), "anchors": plan["anchors"], "model_sets": providers,
        "configuration": {p: {k: resolve_configuration(plan, p).get(k) for k in ("provider", "model", "reasoning_effort")} for p in providers},
        "records": records, "head_commit": git_output(["rev-parse", "HEAD"], PROJECT_ROOT),
        "expectations": expect, "window": window, "factor_ledger": ledger,
        "descriptive": descriptive_tables(reports),
        "closure_rule": {"both_audits_complete": all(r["status"] == "COMPLETE" for r in reports.values()),
                         "ledger_pass": ledger["status"] == "PASS",
                         "M1_to_M6_assessed": all(expect[k]["verdict"] in ("consistent", "contradicted") for k in ("M1", "M2", "M3", "M4", "M5", "M6")),
                         "M7_assessed": expect["M7"]["verdict"] in ("consistent", "contradicted"),
                         "closable": closable},
        "problems": problems, "status": "COMPLETE" if not problems else "COMPLETE WITH PROBLEMS",
        "boundary": ("Model sets are reported separately and never pooled; no mean crosses providers. M1 to M6 compare "
                     "verdicts and signs between two audits produced by the Gate 3A rules unchanged; M7 is the Gate 3C "
                     "drift gauge. No significance test, no threshold chosen after inspection, no drift correction, no "
                     "ranking of models, no claim about effort equivalence, no causal claim about provider. A "
                     "contradiction in one set is reported as 'did not replicate under that provider' and nothing more."),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }


def render_synthesis(r: dict[str, Any]) -> str:
    e = r["expectations"]
    L = [f"# EXP-003 Gate {r['gate']} Synthesis v0.1", "", "## Status", "", f"**{r['status']}**", "", r["boundary"], "",
         "## Provenance", "",
         f"- Specification `{r['spec_version']}`; per-set rules `{r['rules_version']}`",
         f"- Plan `{r['plan_version']}` (status `{r['plan_status']}`, sha256 `{r['plan_sha256']}`); plan freeze commit `{r['anchors'].get('plan_freeze_commit')}`",
         f"- HEAD at synthesis time: `{r['head_commit']}`", ""]
    for p in r["model_sets"]:
        rec, cfg = r["records"][p], r["configuration"][p]
        L.append(f"- Model set `{p}`: `{cfg['model']}`, effort `{cfg['reasoning_effort']}`; audit `{rec['audit']}` ({rec['audit_status']}, "
                 f"sha256 `{rec['audit_sha256'][:12]}…`); corpus audit `{rec['corpus_audit']}` (sha256 `{rec['corpus_sha256'][:12]}…`); {rec['worlds']} worlds")
    L += ["", "## Pre-registered expectations M1 to M7", "", "| Id | Verdict | Standing | Quantities |", "|---|---|---|---|"]
    for key in ("M1", "M2", "M3", "M4", "M5", "M6", "M7"):
        v = e[key]
        standing = v.get("standing", "primary")
        if key == "M1":
            q = {k: val["verdicts"] for k, val in v["rules"].items()}
        elif key == "M2":
            q = {"orderings": v["orderings"], "rates": v["rates"]}
        elif key == "M3":
            q = {p: val["verdict"] for p, val in v["E5"].items()}
        elif key == "M4":
            q = {p: val["A_inflation_events"] for p, val in v["model_sets"].items()}
        elif key == "M5":
            q = {p: {"macro_failures": len(val["macro_failures"]), "answer_changes": len(val["worlds_with_answer_change_free_vs_lineage"])}
                 for p, val in v["model_sets"].items()}
        elif key == "M6":
            q = {cell: {p: val["sign"] for p, val in c["model_sets"].items()} for cell, c in v["cells"].items()}
        else:
            q = v.get("gauge", {}).get("positions_lineage_deviation_counts", v.get("reason"))
        L.append(f"| {key} | **{v['verdict']}** | {standing} | `{json.dumps(q, default=str)}` |")
    w = r["window"]
    L += ["", "## Execution window", "",
          f"- Status **{w['status']}**: gate span {w['gate_span_days']} days (rule {w['rules']['gate_days']}); anthropic start minus openai close "
          f"{w['anthropic_start_minus_openai_close_hours']} h (rule {w['rules']['arm_hours']}); earliest {w['earliest']}, latest {w['latest']}",
          f"- {w['note']}", ""]
    lg = r["factor_ledger"]
    L += ["## Factor ledger (twin worlds)", "",
          f"- Status **{lg['status']}**; expected differing factors {lg.get('expected_differing_factors')}; "
          f"worlds checked {len(lg.get('worlds', []))}; worlds not exactly provider+model: "
          f"{sum(1 for x in lg.get('worlds', []) if not x.get('exactly_provider_and_model'))}", ""]
    if e["M7"].get("gauge"):
        g = e["M7"]["gauge"]
        L += ["## M7 drift gauge (Gate 3C section 9 rules)", "",
              f"- Contemporary `{e['M7']['contemporary']}` ({', '.join(g['contemporary_dates'])}) against historical `{e['M7']['historical']}` ({', '.join(g['historical_dates'])})",
              f"- Status **{g['status']}**; LINEAGE deviation counts by position: `{json.dumps(g['positions_lineage_deviation_counts'])}`",
              f"- Worlds within ±{g['tolerances']['per_world_mean_excess']}: {g['worlds_within_tolerance']} (required {g['tolerances']['worlds_required']})",
              f"- Wording: {g['wording']}", f"- Consequence: {e['M7']['consequence']}", ""]
    d = r["descriptive"]
    L += ["## Descriptive tables (no verdict)", "", "### Tokens and calls per model set", "", "| Model set | Calls | Tokens |", "|---|---:|---:|"]
    for p, t in d["tokens"].items():
        L.append(f"| `{p}` | {t['calls']} | {t['tokens']} |")
    if "paired_differences" in d:
        L += ["", "### Paired per-firing differences, anthropic minus openai certainty_excess (mean by set and condition)", "",
              "| Set | free | lineage |", "|---|---:|---:|"]
        for set_id, conds in d["paired_differences"]["mean_by_set_and_condition"].items():
            L.append(f"| `{set_id}` | {conds.get('free')} | {conds.get('lineage')} |")
    L += ["", "### Provenance marks and direction counts per model set (post-seed events)", "",
          "| Model set | Set / condition | Events | agent-as-source rate | Mean erosion | A inflation | Discounts | Inflations |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    for p, per in d["provenance_and_direction"].items():
        for key, v in per.items():
            L.append(f"| `{p}` | `{key}` | {v['events']} | {v['agent_as_source_rate']} | {v['mean_erosion']} | {v['A_inflation_events']} | {v['discount_events']} | {v['inflation_events']} |")
    c = r["closure_rule"]
    L += ["", "## Closure rule", "", f"- Both audits complete: {c['both_audits_complete']}; ledger PASS: {c['ledger_pass']}; "
          f"M1 to M6 assessed: {c['M1_to_M6_assessed']}; M7 assessed: {c['M7_assessed']}; **closable: {c['closable']}**", "",
          "## Problems", ""]
    L += [f"- {p}" for p in r["problems"]] or ["None."]
    L += ["", "## Boundary", "", r["boundary"], ""]
    return "\n".join(L)


# --------------------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, default=EXP003 / "GATE_3M_PLAN_v0.1.json")
    parser.add_argument("--stage", default=STAGE)
    parser.add_argument("--model-set", default=None, help="audit this provider's model set")
    parser.add_argument("--synthesis", action="store_true", help="assess M1 to M7 from the per-model-set audits")
    parser.add_argument("--archive-root", type=Path, default=None)
    parser.add_argument("--out-dir", type=Path, default=None, help="default experiments/EXP_003/audits/gate_<x>/")
    parser.add_argument("--corpus-audit", type=Path, default=None, help="with --model-set: the model set's corpus audit record")
    parser.add_argument("--historical-archive-root", type=Path, default=None, help="with --synthesis: root holding gate_3a/ (default the archive root)")
    parser.add_argument("--historical-corpus-audit", type=Path, default=None, help="with --synthesis: Gate 3A Set 001 corpus audit record")
    args = parser.parse_args()
    plan = load_plan(args.plan)
    gate = plan["gate"]
    archive_root = args.archive_root or DEFAULT_ARCHIVE_ROOT
    out_dir = args.out_dir or (AUDITS / f"gate_{gate.lower()}")
    out_dir.mkdir(parents=True, exist_ok=True)
    if bool(args.model_set) == bool(args.synthesis):
        raise SystemExit("pass exactly one of --model-set <provider> or --synthesis")

    if args.model_set:
        corpus_file = args.corpus_audit or corpus_audit_path(gate, args.stage, args.model_set, args.out_dir)
        report = audit_model_set(args.plan, args.stage, args.model_set, archive_root, corpus_file)
        stem = audit_stem(gate, args.stage, args.model_set, out_dir)
        json_path, md_path = output_paths(stem)
        json_path.write_text(json.dumps(report, indent=2, default=str) + "\n", encoding="utf-8")
        md_path.write_text(render_model_set_markdown(report), encoding="utf-8")
        verdicts = ", ".join(f"{k}={report['expectations'][k]['verdict']}" for k in E_RULES)
        print(f"{report['status']}: model set {args.model_set}, {sum(s['worlds'] for s in report['sets'].values())} worlds; {verdicts}")
        print(f"wrote {stem}.json and .md")
        if report["problems"]:
            raise SystemExit(1)
        return

    hist_root = args.historical_archive_root or archive_root
    hist_corpus = args.historical_corpus_audit or (AUDITS / GAUGE_HISTORICAL[0] / GAUGE_HISTORICAL[2])
    report = synthesize(args.plan, archive_root, out_dir, hist_root, hist_corpus, args.stage)
    stem = synthesis_stem(gate, out_dir)
    json_path, md_path = output_paths(stem)
    json_path.write_text(json.dumps(report, indent=2, default=str) + "\n", encoding="utf-8")
    md_path.write_text(render_synthesis(report), encoding="utf-8")
    verdicts = ", ".join(f"{k}={report['expectations'][k]['verdict']}" for k in ("M1", "M2", "M3", "M4", "M5", "M6", "M7"))
    print(f"{report['status']}: {verdicts}; window {report['window']['status']}; ledger {report['factor_ledger']['status']}; closable {report['closure_rule']['closable']}")
    print(f"wrote {stem}.json and .md")
    if report["problems"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
