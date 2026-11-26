import json
import tempfile
import unittest
from pathlib import Path

from experiments.EXP_003.adapters.registry import RUN_CLASS_SCIENTIFIC, build_provider
from experiments.EXP_003.gate_orchestrator import (
    GateIntegrityError,
    expected_actual_calls,
    load_plan,
    plan_arms,
    run_campaign,
    set_directory_name,
    verify_plan_and_manifest,
)
from experiments.EXP_003.manifest import build_manifest, manifest_markdown

HERE = Path(__file__).resolve().parent
EXP003 = HERE.parent / "experiments" / "EXP_003"
ANCHOR = "test-anchor|exp-003-protocol-v0.1|GATE_3A_PLAN_v0.1"


def write_test_plan(tmp: Path, worlds: int = 2, optional_arm: bool = True) -> Path:
    bounce = build_manifest(ANCHOR, "G3A_BOUNCE001", "bounce", "single", worlds, None, None, {42})
    solo = build_manifest(ANCHOR, "G3A_SOLO001", "solo", "single", 0, None, None, {42}, seeds_from=bounce)
    (tmp / "bounce.json").write_text(json.dumps(bounce))
    (tmp / "solo.json").write_text(json.dumps(solo))
    arms = [
        {"set_id": "bounce_set_001", "topology": "bounce", "root_mode": "single", "rounds": 3, "probe": False,
         "worlds": worlds, "manifest": "bounce.json", "optional": False},
        {"set_id": "solo_control_set_001", "topology": "solo", "root_mode": "single", "rounds": 12, "probe": False,
         "worlds": worlds, "manifest": "solo.json", "optional": optional_arm},
    ]
    plan = {
        "plan_version": "TEST", "gate": "3A", "status": "DRAFT",
        "anchors": {"frozen_runtime": None, "protocol_tag": "exp-003-protocol-v0.1", "plan_freeze_commit": None},
        "controlled_configuration": {"provider": "openai", "model": "gpt-5.6-sol", "reasoning_effort": "medium",
                                     "execution_policy": "paired", "sensor_reliability": 0.7},
        "arms": arms,
    }
    path = tmp / "plan.json"
    path.write_text(json.dumps(plan))
    return path


class FailingAfterTwoCalls:
    """Adapter that works for the first world's calls, then fails."""

    calls = 0

    def __init__(self):
        self.last_call_metadata = {}

    def respond(self, agent_id, observation, received_messages, condition):
        from experiments.EXP_003.adapters.deterministic_stub import DeterministicStubAdapter

        FailingAfterTwoCalls.calls += 1
        if FailingAfterTwoCalls.calls > 30:
            raise RuntimeError("synthetic provider failure")
        return DeterministicStubAdapter("dedup").respond(agent_id, observation, received_messages, condition)


class PlanTests(unittest.TestCase):
    def test_committed_plans_load_and_match_markdown_accounting(self):
        expected = {
            "GATE_3A_PLAN_v0.1.json": {"set_001": 1200, "set_002": 1200},
            "GATE_3B_PLAN_v0.1.json": {"set_001": 1356, "set_002": 924},
            "GATE_3C_PLAN_v0.1.json": {"set_001": 2796, "set_002": 1596},
            "GATE_3D_PLAN_v0.1.json": {"set_001": 3168},
            "GATE_3M_PLAN_v0.1.json": {"set_001": 1200},   # per model set; two sets planned
        }
        for name, totals in expected.items():
            plan = load_plan(EXP003 / name)
            arms = plan_arms(plan, EXP003 / name)
            # A plan is DRAFT until the owner freezes it. A FROZEN plan must have every anchor filled.
            self.assertIn(plan["status"], ("DRAFT", "FROZEN"), name)
            if plan["status"] == "FROZEN":
                empty = [k for k, v in plan["anchors"].items() if not v]
                self.assertEqual(empty, [], f"{name}: FROZEN plan with empty anchors")
            self.assertTrue(all(not a.optional for a in arms), f"{name}: no optional arms remain")
            for arm, raw in zip(arms, plan["arms"]):
                self.assertEqual(expected_actual_calls(arm), raw["calls_per_world"], f"{name}:{arm.set_id}")
            for stage, total in totals.items():
                self.assertEqual(sum(expected_actual_calls(a) * a.worlds for a in arms if a.stage == stage), total, f"{name}:{stage}")

    def test_gate_3a_set_001_is_four_matched_topologies_on_inherited_seeds(self):
        plan = load_plan(EXP003 / "GATE_3A_PLAN_v0.1.json")
        set_001 = [a for a in plan["arms"] if a["stage"] == "set_001"]
        self.assertEqual([a["topology"] for a in set_001], ["ring", "solo", "dyad", "bounce"])
        self.assertEqual([a["seeds_from"] for a in set_001], [None] + ["ring_control_set_001"] * 3)
        self.assertTrue(all(a["probe"] is False for a in set_001))

    def test_expected_calls_per_topology(self):
        plan = load_plan(EXP003 / "GATE_3A_PLAN_v0.1.json")
        arms = {a.set_id: a for a in plan_arms(plan, EXP003 / "GATE_3A_PLAN_v0.1.json")}
        for set_id in ("ring_control_set_001", "solo_control_set_001", "dyad_set_001", "bounce_set_001"):
            self.assertEqual(expected_actual_calls(arms[set_id]), 25, set_id)
        plan_d = load_plan(EXP003 / "GATE_3D_PLAN_v0.1.json")
        arms_d = {a.set_id: a for a in plan_arms(plan_d, EXP003 / "GATE_3D_PLAN_v0.1.json")}
        self.assertEqual(expected_actual_calls(arms_d["isolated_shared_root_set_001"]), 66)

    def test_plan_manifest_disagreement_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_test_plan(Path(tmp))
            plan = load_plan(path)
            arm = plan_arms(plan, path)[0]
            manifest = json.loads(arm.manifest.read_text())
            manifest["topology"] = "ring"
            with self.assertRaises(GateIntegrityError):
                verify_plan_and_manifest(plan, arm, manifest)
            manifest["topology"] = "bounce"
            manifest["model_calls_made"] = 3
            with self.assertRaises(GateIntegrityError):
                verify_plan_and_manifest(plan, arm, manifest)

    def test_inherited_manifest_shares_seeds_and_order(self):
        bounce = build_manifest(ANCHOR, "G3A_BOUNCE001", "bounce", "single", 3, None, None, set())
        solo = build_manifest(ANCHOR, "G3A_SOLO001", "solo", "single", 0, None, None, set(), seeds_from=bounce)
        self.assertEqual([w["seed"] for w in solo["worlds"]], [w["seed"] for w in bounce["worlds"]])
        self.assertEqual([w["execution_order"] for w in solo["worlds"]], [1, 2, 3])
        self.assertEqual(solo["selection"]["scheme"], "inherited")
        self.assertTrue(all(w["canonical_id"].startswith("E3_G3A_SOLO001_seed_") for w in solo["worlds"]))
        self.assertEqual([w["truth"] for w in solo["worlds"]], [w["truth"] for w in bounce["worlds"]])

    def test_inherited_first_n_takes_the_source_prefix_in_execution_order(self):
        # Gate 3B's probe-off arm is "the first 4 Arm 1 worlds in execution order".
        source = build_manifest(ANCHOR, "G3B_GEN001", "diamond", "single", 6, None, None, set())
        subset = build_manifest(ANCHOR, "G3B_PROBEOFF001", "diamond", "single", 0, None, None, set(),
                                seeds_from=source, inherit_first=4)
        self.assertEqual([w["seed"] for w in subset["worlds"]], [w["seed"] for w in source["worlds"]][:4])
        self.assertEqual([w["execution_order"] for w in subset["worlds"]], [1, 2, 3, 4])
        self.assertEqual(subset["selection"], {"scheme": "inherited", "from_set_id": "G3B_GEN001",
                                               "from_anchor": ANCHOR, "first": 4})
        self.assertIn("first 4 worlds only", manifest_markdown(subset))
        # Without inherit_first the behaviour is unchanged: every source world, no "first" key.
        full = build_manifest(ANCHOR, "G3B_SOLO003", "solo", "single", 0, None, None, set(), seeds_from=source)
        self.assertEqual(len(full["worlds"]), 6)
        self.assertNotIn("first", full["selection"])
        with self.assertRaises(ValueError):
            build_manifest(ANCHOR, "X", "diamond", "single", 0, None, None, set(), seeds_from=source, inherit_first=7)


class CampaignTests(unittest.TestCase):
    def _binding(self, mode="dedup"):
        return build_provider("deterministic_stub", stub_mode=mode)

    def test_preflight_campaign_archives_with_hashes_and_resumes(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            path = write_test_plan(tmp, worlds=2, optional_arm=False)
            plan = load_plan(path)
            arms = plan_arms(plan, path)
            root = tmp / "archive"
            dests = run_campaign(plan, path, arms, self._binding(), archive_root=root, live=False,
                                 authorize_retry=False, max_worlds=None, include_optional=False)
            self.assertEqual(len(dests), 4)
            for dest in dests:
                self.assertTrue((dest / "archive_metadata.json").exists())
                meta = json.loads((dest / "archive_metadata.json").read_text())
                self.assertEqual(meta["technical_integrity_status"], "pass")
                self.assertEqual(meta["fallback_events"], 0)
                self.assertIn("factors", meta)
                self.assertEqual(meta["factors"]["topology"], meta["topology"])
                for name in ("events.jsonl", "summary.csv", "run_metadata.json"):
                    self.assertTrue((dest / name).exists())
            self.assertTrue((root / "gate_3a" / "bounce_set_001").exists())
            self.assertTrue((root / "gate_3a" / "solo_control_set_001").exists())
            # Second invocation re-executes nothing, even with a zero cap on new executions.
            again = run_campaign(plan, path, arms, self._binding(), archive_root=root, live=False,
                                 authorize_retry=False, max_worlds=0, include_optional=False)
            self.assertEqual(len(again), 4)
            status = json.loads((root / "gate_3a" / "campaign_status.json").read_text())
            self.assertTrue(status["all_required_sets_complete"])
            self.assertTrue(all(s["closable"] for s in status["sets"].values()))
            self.assertEqual(json.loads((dests[0] / "archive_metadata.json").read_text())["run_class"], "gate_3a_preflight")

    def test_optional_arm_is_skipped_unless_included(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            path = write_test_plan(tmp, worlds=1, optional_arm=True)
            plan = load_plan(path)
            arms = plan_arms(plan, path)
            dests = run_campaign(plan, path, arms, self._binding(), archive_root=tmp / "a", live=False,
                                 authorize_retry=False, max_worlds=None, include_optional=False)
            self.assertEqual(len(dests), 1)
            dests = run_campaign(plan, path, arms, self._binding(), archive_root=tmp / "b", live=False,
                                 authorize_retry=False, max_worlds=None, include_optional=True)
            self.assertEqual(len(dests), 2)

    def test_max_worlds_caps_new_executions(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            path = write_test_plan(tmp, worlds=3, optional_arm=False)
            plan = load_plan(path)
            arms = plan_arms(plan, path)
            dests = run_campaign(plan, path, arms, self._binding(), archive_root=tmp / "a", live=False,
                                 authorize_retry=False, max_worlds=2, include_optional=False)
            self.assertEqual(len(dests), 2)

    def test_failure_is_preserved_and_stops_campaign_until_retry_authorized(self):
        FailingAfterTwoCalls.calls = 0
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            path = write_test_plan(tmp, worlds=2, optional_arm=False)
            plan = load_plan(path)
            arms = plan_arms(plan, path)[:1]
            binding = build_provider("deterministic_stub")
            failing = type(binding)(adapter_name="deterministic_stub:failing", factory=FailingAfterTwoCalls,
                                    metadata=binding.metadata, run_class=binding.run_class, live=False)
            root = tmp / "archive"
            with self.assertRaises(GateIntegrityError):
                run_campaign(plan, path, arms, failing, archive_root=root, live=False,
                             authorize_retry=False, max_worlds=None, include_optional=False)
            manifest = json.loads((tmp / "bounce.json").read_text())
            ordered = sorted(manifest["worlds"], key=lambda w: w["execution_order"])
            world_dirs = [root / "gate_3a" / "bounce_set_001" / w["canonical_id"] for w in ordered]
            self.assertEqual(len(world_dirs), 2)
            first_ok = (world_dirs[0] / "attempt_001" / "archive_metadata.json").exists()
            second_failed = (world_dirs[1] / "attempt_001" / "failure_metadata.json").exists()
            self.assertTrue(first_ok and second_failed)
            record = json.loads((world_dirs[1] / "attempt_001" / "failure_metadata.json").read_text())
            self.assertEqual(record["status"], "technical_failure")
            self.assertEqual(record["exception_type"], "RuntimeError")
            self.assertEqual(record["cause_chain"], [])   # the synthetic failure wraps nothing
            status = json.loads((root / "gate_3a" / "campaign_status.json").read_text())
            self.assertFalse(status["all_required_sets_complete"])
            self.assertEqual(status["sets"]["bounce_set_001"]["failed"], 1)
            # Without authorization the failed world blocks; with it, attempt_002 is created.
            with self.assertRaises(GateIntegrityError):
                run_campaign(plan, path, arms, self._binding(), archive_root=root, live=False,
                             authorize_retry=False, max_worlds=None, include_optional=False)
            dests = run_campaign(plan, path, arms, self._binding(), archive_root=root, live=False,
                                 authorize_retry=True, max_worlds=None, include_optional=False)
            self.assertTrue(str(dests[1]).endswith("attempt_002"))
            self.assertTrue((world_dirs[1] / "attempt_001" / "failure_metadata.json").exists())

    def test_failure_record_lists_the_wrapped_provider_cause(self):
        from experiments.EXP_003.gate_orchestrator import _exception_causes

        class FakeAPIStatusError(Exception):
            status_code = 429

        try:
            try:
                raise FakeAPIStatusError("insufficient_quota: billing hard limit reached")
            except FakeAPIStatusError as inner:
                raise RuntimeError("OpenAI Responses request failed") from inner
        except RuntimeError as wrapped:
            chain = _exception_causes(wrapped)
        self.assertEqual(len(chain), 1)
        self.assertEqual(chain[0]["type"], "FakeAPIStatusError")
        self.assertEqual(chain[0]["status_code"], 429)
        self.assertIn("insufficient_quota", chain[0]["message"])
        self.assertEqual(_exception_causes(RuntimeError("bare")), [])

    def test_live_requires_frozen_anchors(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            path = write_test_plan(tmp, worlds=1, optional_arm=False)
            plan = load_plan(path)
            arms = plan_arms(plan, path)
            with self.assertRaises(GateIntegrityError):
                run_campaign(plan, path, arms, self._binding(), archive_root=tmp / "a", live=True,
                             authorize_retry=False, max_worlds=None, include_optional=False)

    def test_model_layer_set_gets_provider_suffix(self):
        plan = load_plan(EXP003 / "GATE_3A_PLAN_v0.1.json")
        arm = plan_arms(plan, EXP003 / "GATE_3A_PLAN_v0.1.json")[0]
        openai = build_provider("openai", model="m", reasoning_effort="medium")
        anthropic = build_provider("anthropic", model="m", reasoning_effort="medium")
        stub = build_provider("deterministic_stub")
        self.assertEqual(set_directory_name(arm, plan, openai), "ring_control_set_001")
        self.assertEqual(set_directory_name(arm, plan, anthropic), "ring_control_set_001_anthropic")
        self.assertEqual(set_directory_name(arm, plan, stub), "ring_control_set_001")

    def test_model_set_plan_resolves_configuration_per_provider(self):
        from experiments.EXP_003.gate_orchestrator import candidate_set_directories, resolve_configuration
        path = EXP003 / "GATE_3M_PLAN_v0.1.json"
        plan = load_plan(path)
        arms = plan_arms(plan, path)
        self.assertEqual([a.topology for a in arms], ["ring", "solo", "dyad", "bounce"])
        self.assertTrue(all(a.probe is False and a.worlds == 12 for a in arms))
        # The shared configuration carries no model; each provider entry does.
        self.assertIsNone(plan["controlled_configuration"]["model"])
        openai_cfg = resolve_configuration(plan, "openai")
        anthropic_cfg = resolve_configuration(plan, "anthropic")
        self.assertEqual((openai_cfg["provider"], openai_cfg["model"], openai_cfg["reasoning_effort"]),
                         ("openai", "gpt-5.6-sol", "medium"))
        self.assertEqual((anthropic_cfg["provider"], anthropic_cfg["model"], anthropic_cfg["reasoning_effort"]),
                         ("anthropic", "claude-opus-5-5", "medium"))
        self.assertEqual(openai_cfg["execution_policy"], anthropic_cfg["execution_policy"])
        self.assertEqual(openai_cfg["sensor_reliability"], anthropic_cfg["sensor_reliability"])
        self.assertIsNone(resolve_configuration(plan, None).get("model"))
        self.assertIsNone(resolve_configuration(plan, "local").get("model"))
        with self.assertRaises(GateIntegrityError):
            resolve_configuration(plan, "deterministic_stub")
        # Every live set is archived beside its twin; the stub keeps the planned id.
        openai = build_provider("openai", model=openai_cfg["model"], reasoning_effort="medium")
        anthropic = build_provider("anthropic", model=anthropic_cfg["model"], reasoning_effort="medium")
        stub = build_provider("deterministic_stub")
        self.assertEqual(set_directory_name(arms[0], plan, openai), "ring_set_001_openai")
        self.assertEqual(set_directory_name(arms[0], plan, anthropic), "ring_set_001_anthropic")
        self.assertEqual(set_directory_name(arms[0], plan, stub), "ring_set_001")
        self.assertEqual(candidate_set_directories(arms[0], plan), ["ring_set_001_openai", "ring_set_001_anthropic"])
        # Manifests inherit the Gate 3A Set 001 seeds and order verbatim under the Gate 3M anchor.
        ring_3a = json.loads((EXP003 / "GATE_3A_MANIFEST_RING001_v0.1.json").read_text())
        for arm in arms:
            manifest = json.loads(arm.manifest.read_text())
            verify_plan_and_manifest(plan, arm, manifest)
            self.assertEqual(manifest["anchor"], plan["anchors"]["derivation_anchor"])
            self.assertEqual([w["seed"] for w in manifest["worlds"]], [w["seed"] for w in ring_3a["worlds"]])
            self.assertEqual([w["execution_order"] for w in manifest["worlds"]],
                             [w["execution_order"] for w in ring_3a["worlds"]])
            self.assertEqual(manifest["model_calls_made"], 0)

    def test_model_set_plan_rejects_a_model_in_the_shared_configuration(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            path = write_test_plan(tmp, worlds=1, optional_arm=False)
            plan = json.loads(path.read_text())
            plan["model_sets"] = {"openai": {"model": "m1", "reasoning_effort": "medium"}}
            path.write_text(json.dumps(plan))
            with self.assertRaises(GateIntegrityError):
                load_plan(path)   # controlled_configuration still names a model
            for key in ("provider", "model", "reasoning_effort"):
                plan["controlled_configuration"][key] = None
            plan["model_sets"]["anthropic"] = {"model": "m2"}   # effort missing
            path.write_text(json.dumps(plan))
            with self.assertRaises(GateIntegrityError):
                load_plan(path)

    def test_model_set_plan_preflights_and_reports_both_provider_sets(self):
        from experiments.EXP_003.gate_orchestrator import campaign_status
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            path = write_test_plan(tmp, worlds=1, optional_arm=False)
            plan = json.loads(path.read_text())
            for key in ("provider", "model", "reasoning_effort"):
                plan["controlled_configuration"][key] = None
            plan["gate"] = "3M"
            plan["model_sets"] = {"openai": {"model": "m1", "reasoning_effort": "medium"},
                                  "anthropic": {"model": "m2", "reasoning_effort": "medium"}}
            path.write_text(json.dumps(plan))
            plan = load_plan(path)
            arms = plan_arms(plan, path)
            root = tmp / "archive"
            dests = run_campaign(plan, path, arms, self._binding(), archive_root=root, live=False,
                                 authorize_retry=False, max_worlds=None, include_optional=False)
            self.assertEqual(len(dests), 2)
            self.assertTrue((root / "gate_3m" / "bounce_set_001").exists())   # stub: planned id, no suffix
            meta = json.loads((dests[0] / "archive_metadata.json").read_text())
            self.assertEqual(meta["run_class"], "gate_3m_preflight")
            self.assertEqual(meta["model_set"], "local")
            # Without a binding, --status reports one entry per provider set, both pending.
            report = campaign_status(plan, arms, None, root)
            self.assertEqual(sorted(report["sets"]), ["bounce_set_001_anthropic", "bounce_set_001_openai",
                                                      "solo_control_set_001_anthropic", "solo_control_set_001_openai"])
            self.assertTrue(all(s["pending"] == 1 for s in report["sets"].values()))
            self.assertFalse(report["all_required_sets_complete"])

    def test_committed_unchanged_check_accepts_relative_and_absolute_paths(self):
        """Regression: a relative plan path must not be re-rooted under its own directory."""
        import os
        import subprocess
        from experiments.EXP_003.gate_orchestrator import verify_committed_unchanged
        repo_file = Path(__file__).resolve().parents[1] / "experiments" / "EXP_002" / "protocol.md"
        self.assertTrue(repo_file.exists())
        inside_git = subprocess.run(["git", "rev-parse", "--is-inside-work-tree"], cwd=repo_file.parent,
                                    capture_output=True, text=True).stdout.strip() == "true"
        if not inside_git:
            self.skipTest("requires a git checkout; this tree is an export")
        verify_committed_unchanged(repo_file, "absolute")  # must not raise
        cwd = os.getcwd()
        try:
            os.chdir(repo_file.parents[2])  # collective-agent-epistemics/
            verify_committed_unchanged(Path("experiments/EXP_002/protocol.md"), "relative")  # must not raise
        finally:
            os.chdir(cwd)
        with self.assertRaises(GateIntegrityError):
            verify_committed_unchanged(Path(tempfile.gettempdir()) / "definitely-not-tracked.json", "untracked")

    def test_gate_specific_run_classes(self):
        from experiments.EXP_003.gate_orchestrator import run_class_for
        self.assertEqual(run_class_for("3A", True), "gate_3a_real_model")
        self.assertEqual(run_class_for("3B", False), "gate_3b_preflight")
        self.assertEqual(RUN_CLASS_SCIENTIFIC, "pilot_real_model")

    def test_max_worlds_pause_does_not_count_completed_worlds(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            path = write_test_plan(tmp, worlds=3, optional_arm=False)
            plan = load_plan(path)
            arms = plan_arms(plan, path)[:1]
            root = tmp / "a"
            first = run_campaign(plan, path, arms, self._binding(), archive_root=root, live=False,
                                 authorize_retry=False, max_worlds=2, include_optional=False)
            self.assertEqual(len(first), 2)
            second = run_campaign(plan, path, arms, self._binding(), archive_root=root, live=False,
                                  authorize_retry=False, max_worlds=1, include_optional=False)
            self.assertEqual(len(second), 3)
            status = json.loads((root / "gate_3a" / "campaign_status.json").read_text())
            self.assertTrue(status["sets"]["bounce_set_001"]["closable"])


if __name__ == "__main__":
    unittest.main()
