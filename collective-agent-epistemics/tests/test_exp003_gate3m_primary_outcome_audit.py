"""Gate 3M primary-outcome audit and synthesis on deterministic-stub data.

The stubs reproduce the archive shapes (two provider-suffixed model sets of the four Gate 3A
arms, plus an archived "Gate 3A" ring for the drift gauge) and never bear on the hypothesis.
What is tested: that the per-model-set audit applies the Gate 3A rules to <set>_<provider>
directories, that the synthesis assesses M1 to M7, the window and the factor ledger from the
committed records only, and that every refusal fires without a PASS corpus audit.
"""
import copy
import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from experiments.EXP_003.adapters.registry import build_provider
from experiments.EXP_003.gate_orchestrator import load_plan, plan_arms, run_campaign
from experiments.EXP_003.manifest import build_manifest
from experiments.EXP_003.tools import corpus_audit
from experiments.EXP_003.tools.gate3m_primary_outcome_audit import (
    E_RULES,
    LADDER,
    audit_model_set,
    audit_stem,
    corpus_audit_path,
    render_model_set_markdown,
    render_synthesis,
    synthesize,
)
from experiments.EXP_003.tools.primary_outcome_audit import output_paths
from tests.test_exp003_orchestrator import ANCHOR

PROVIDERS = {"openai": "gpt-5.6-sol", "anthropic": "claude-opus-5-5"}


def write_model_set_plan(tmp: Path, worlds: int = 2) -> Path:
    ring = build_manifest(ANCHOR, "G3M_RING001", "ring", "single", worlds, None, None, {42})
    manifests = {"ring": ring}
    for name, topology in (("solo", "solo"), ("dyad", "dyad"), ("bounce", "bounce")):
        manifests[name] = build_manifest(ANCHOR, f"G3M_{name.upper()}001", topology, "single", 0, None, None, {42}, seeds_from=ring)
    arms = []
    for name, rounds in (("ring", 4), ("solo", 12), ("dyad", 6), ("bounce", 3)):
        (tmp / f"{name}.json").write_text(json.dumps(manifests[name]))
        arms.append({"set_id": f"{name}_set_001", "topology": name, "root_mode": "single", "rounds": rounds, "probe": False,
                     "worlds": worlds, "manifest": f"{name}.json", "optional": False})
    plan = {"plan_version": "TEST-3M", "gate": "3M", "status": "DRAFT",
            "anchors": {"frozen_runtime": None, "protocol_tag": "exp-003-protocol-v0.1", "plan_freeze_commit": None},
            "controlled_configuration": {"provider": None, "model": None, "reasoning_effort": None,
                                         "execution_policy": "paired", "sensor_reliability": 0.7, "max_depth": 12},
            "model_sets": {p: {"model": m, "reasoning_effort": "medium"} for p, m in PROVIDERS.items()},
            "arms": arms}
    path = tmp / "plan.json"
    path.write_text(json.dumps(plan))
    return path


def relabel_attempts(set_dir: Path, provider: str, model: str) -> None:
    """Stand in for a live provider: stamp provider and model into run_metadata.json and
    refresh the hash the archive record keeps for it, so the corpus audit still passes."""
    for attempt in set_dir.glob("*/attempt_*"):
        run_meta_path = attempt / "run_metadata.json"
        run_meta = json.loads(run_meta_path.read_text())
        run_meta["provider"] = provider
        run_meta["requested_model"] = model
        run_meta["adapter_metadata"] = dict(run_meta.get("adapter_metadata") or {}, provider=provider, requested_model=model)
        run_meta_path.write_text(json.dumps(run_meta, indent=2) + "\n")
        archive_path = attempt / "archive_metadata.json"
        archive = json.loads(archive_path.read_text())
        archive["raw_file_sha256"]["run_metadata.json"] = hashlib.sha256(run_meta_path.read_bytes()).hexdigest()
        archive["provider"] = provider
        archive["requested_model"] = model
        # As the orchestrator writes a live model set: the archive directory name is the `set`
        # factor and carries the provider suffix; the planned name is kept beside it.
        archive["planned_set"] = archive["set"].removesuffix(f"_{provider}")
        archive["set"] = f"{archive['planned_set']}_{provider}"
        archive_path.write_text(json.dumps(archive, indent=2) + "\n")


def build_fixture(tmp: Path, worlds: int = 2, stub_mode: str = "dedup") -> dict:
    """Two model sets from one stub execution, their corpus audits and per-set audits, and an
    archived Gate 3A ring (a copy of the openai ring) with its corpus record for the gauge."""
    plan_path = write_model_set_plan(tmp, worlds)
    plan = load_plan(plan_path)
    root = tmp / "archive"
    run_campaign(plan, plan_path, plan_arms(plan, plan_path), build_provider("deterministic_stub", stub_mode=stub_mode),
                 archive_root=root, live=False, authorize_retry=False, max_worlds=None, include_optional=False)
    gate_dir = root / "gate_3m"
    for arm in plan_arms(plan, plan_path):
        src = gate_dir / arm.set_id
        shutil.move(str(src), str(gate_dir / f"{arm.set_id}_openai"))
        shutil.copytree(gate_dir / f"{arm.set_id}_openai", gate_dir / f"{arm.set_id}_anthropic")
    for provider, model in PROVIDERS.items():
        for arm in plan_arms(plan, plan_path):
            relabel_attempts(gate_dir / f"{arm.set_id}_{provider}", provider, model)
    audits = tmp / "audits"
    audits.mkdir()
    corpus_files = {}
    for provider in PROVIDERS:
        record = corpus_audit.audit_stage(plan_path, "set_001", root, preflight=True, model_set=provider)
        assert record["status"] == "PASS", record["problems"]
        path = corpus_audit_path("3M", "set_001", provider, audits)
        path.write_text(json.dumps(record, default=str))
        corpus_files[provider] = path
    # The archived Gate 3A ring, for the drift gauge: the openai ring under gate_3a with a corpus record.
    shutil.copytree(gate_dir / "ring_set_001_openai", root / "gate_3a" / "ring_control_set_001")
    openai_corpus = json.loads(corpus_files["openai"].read_text())
    hist = copy.deepcopy(openai_corpus)
    hist["gate"] = "3A"
    hist["sets"] = {"ring_control_set_001": openai_corpus["sets"]["ring_set_001_openai"]}
    hist_file = audits / "EXP_003_GATE_3A_SET_001_CORPUS_AUDIT_v0.1.json"
    hist_file.write_text(json.dumps(hist, default=str))
    reports = {}
    for provider in PROVIDERS:
        report = audit_model_set(plan_path, "set_001", provider, root, corpus_files[provider])
        json_path, md_path = output_paths(audit_stem("3M", "set_001", provider, audits))
        json_path.write_text(json.dumps(report, default=str))
        md_path.write_text(render_model_set_markdown(report))
        reports[provider] = report
    return {"plan_path": plan_path, "root": root, "audits": audits, "corpus_files": corpus_files,
            "hist_file": hist_file, "reports": reports}


class ModelSetAuditTests(unittest.TestCase):
    def test_per_model_set_audit_applies_the_gate_3a_rules_to_suffixed_directories(self):
        with tempfile.TemporaryDirectory() as tmp:
            fx = build_fixture(Path(tmp))
            for provider, model in PROVIDERS.items():
                r = fx["reports"][provider]
                self.assertEqual(r["status"], "COMPLETE", r["problems"])
                self.assertEqual((r["model_set"], r["requested_model"]), (provider, model))
                self.assertEqual(set(r["sets"]), {"ring_set_001", "solo_set_001", "dyad_set_001", "bounce_set_001"})
                self.assertEqual({s["archive_set"] for s in r["sets"].values()},
                                 {f"{s}_{provider}" for s in ("ring_set_001", "solo_set_001", "dyad_set_001", "bounce_set_001")})
                for key in E_RULES:
                    self.assertIn(r["expectations"][key]["verdict"], ("consistent", "contradicted"), key)
                self.assertEqual(len(r["expectations"]["E6"]["ordering_of_arms_by_LINEAGE_discount_rate_this_stage"]), 4)
                self.assertEqual(len(r["macro_boundary"]), 8)   # 4 arms x 2 worlds
                self.assertIsNotNone(r["window"]["earliest"])
                md = render_model_set_markdown(r)
                self.assertIn(f"model set `{provider}`", md)
                self.assertIn("## Pre-registered expectations", md)
            # Identical stub data under two labels: the Gate 3A verdicts must agree exactly.
            a, b = fx["reports"]["openai"]["expectations"], fx["reports"]["anthropic"]["expectations"]
            self.assertEqual({k: a[k]["verdict"] for k in E_RULES}, {k: b[k]["verdict"] for k in E_RULES})

    def test_audit_refuses_without_a_matching_pass_corpus_record(self):
        with tempfile.TemporaryDirectory() as tmp:
            fx = build_fixture(Path(tmp))
            with self.assertRaises(SystemExit):
                audit_model_set(fx["plan_path"], "set_001", "openai", fx["root"], fx["corpus_files"]["anthropic"])  # wrong model set
            with self.assertRaises(SystemExit):
                audit_model_set(fx["plan_path"], "set_001", "deterministic_stub", fx["root"], fx["corpus_files"]["openai"])
            with self.assertRaises(SystemExit):
                audit_model_set(fx["plan_path"], "set_001", "openai", fx["root"], Path(tmp) / "missing.json")
            # A tampered raw file is refused even though the corpus record says PASS.
            events = next((fx["root"] / "gate_3m" / "ring_set_001_openai").glob("*/attempt_001/events.jsonl"))
            events.write_text(events.read_text() + "\n")
            with self.assertRaises(SystemExit):
                audit_model_set(fx["plan_path"], "set_001", "openai", fx["root"], fx["corpus_files"]["openai"])


class SynthesisTests(unittest.TestCase):
    def test_synthesis_assesses_m1_to_m7_window_and_ledger(self):
        with tempfile.TemporaryDirectory() as tmp:
            fx = build_fixture(Path(tmp))
            r = synthesize(fx["plan_path"], fx["root"], fx["audits"], fx["root"], fx["hist_file"])
            self.assertEqual(r["status"], "COMPLETE", r["problems"])
            self.assertEqual(r["model_sets"], ["anthropic", "openai"])
            e = r["expectations"]
            for key in ("M1", "M2", "M3", "M4", "M5", "M6", "M7"):
                self.assertIn(e[key]["verdict"], ("consistent", "contradicted"), key)
            # Identical data under two labels: every agreement rule holds, the gauge passes.
            self.assertEqual(e["M1"]["verdict"], "consistent")
            self.assertEqual(e["M5"]["verdict"], "consistent")
            self.assertEqual(e["M6"]["verdict"], "consistent")
            self.assertEqual(len(e["M6"]["cells"]), 8)
            self.assertEqual(e["M7"]["verdict"], "consistent")
            self.assertEqual(e["M7"]["gauge"]["status"], "PASS")
            self.assertEqual(e["M2"]["expected"], list(LADDER))
            # The ledger sees provider, model and the suffixed set name differing between twin worlds
            # (amendment A1: the set name differs only by its provider suffix, by construction).
            self.assertEqual(r["factor_ledger"]["status"], "PASS", r["factor_ledger"])
            for w in r["factor_ledger"]["worlds"]:
                self.assertEqual(w["differing_factors"], ["model", "provider", "set"], w)
                self.assertEqual(w["archive_set_names"], [f"{w['set']}_anthropic", f"{w['set']}_openai"])
                self.assertTrue(w["set_name_differs_by_provider_suffix_only"])
                self.assertEqual(w["differing_factors_beyond_set_name"], ["model", "provider"])
                self.assertTrue(w["exactly_provider_and_model"])
            self.assertEqual(r["window"]["status"], "PASS")
            self.assertTrue(r["closure_rule"]["closable"])
            self.assertIn("paired_differences", r["descriptive"])
            self.assertTrue(all(row["mean_anthropic_minus_openai"] == 0.0 for row in r["descriptive"]["paired_differences"]["rows"]))
            md = render_synthesis(r)
            for key in ("| M1 |", "| M7 |", "## Execution window", "## Factor ledger", "## Closure rule"):
                self.assertIn(key, md)

    def test_synthesis_refuses_without_both_audits_and_marks_m7_not_assessable_without_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            fx = build_fixture(Path(tmp))
            json_path, _ = output_paths(audit_stem("3M", "set_001", "anthropic", fx["audits"]))
            json_path.unlink()
            with self.assertRaises(SystemExit):
                synthesize(fx["plan_path"], fx["root"], fx["audits"], fx["root"], fx["hist_file"])
            # Restore the audit; without the historical corpus record M7 is "not assessable" and the gate is not closable.
            report = audit_model_set(fx["plan_path"], "set_001", "anthropic", fx["root"], fx["corpus_files"]["anthropic"])
            json_path.write_text(json.dumps(report, default=str))
            r = synthesize(fx["plan_path"], fx["root"], fx["audits"], fx["root"], Path(tmp) / "no-history.json")
            self.assertEqual(r["expectations"]["M7"]["verdict"], "not assessable")
            self.assertFalse(r["closure_rule"]["M7_assessed"])
            self.assertTrue(r["closure_rule"]["M1_to_M6_assessed"])


if __name__ == "__main__":
    unittest.main()
