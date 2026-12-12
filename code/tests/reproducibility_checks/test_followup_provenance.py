"""Regression checks for archive-local validation of saved diagnostic results."""

import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


ARCHIVE = Path(__file__).resolve().parents[2]
DURATION = Path("experiment_supplement/duration_stress")
ISOLATED = Path("experiment_supplement/isolated_freeze")
HOLDOUT = Path("experiment_supplement/isolated_timing_holdout")
UNCERTAINTY = Path("experiment_supplement/uncertainty_audit")
sys.path[:0] = [str(ARCHIVE / directory) for directory in (DURATION, ISOLATED, HOLDOUT, UNCERTAINTY)]
import audit_isolated_results as isolated
import audit_timing_holdout as holdout
import run_duration_stress_portable as duration
from analyze_uncertainty import protect_targeted_results


class FollowupProvenanceTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory(prefix="balance_followup_regression_")
        self.addCleanup(temporary.cleanup)
        self.workspace = Path(temporary.name).resolve()
        self.archive = self.workspace / "paper_archive"
        self.results = self.workspace / "recorded_results"
        self.archive.mkdir()
        self.results.mkdir()

    def copy_from_archive(self, path):
        destination = self.archive / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ARCHIVE / path, destination)
        return destination

    def write_case(self, file, scene, stream, scene_column="episode_seed"):
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(f"{scene_column},freeze_seed\n{scene},{stream}\n", encoding="utf-8")

    def test_duration_ignores_neighbor_csv_but_rejects_archived_overlap(self):
        for name in duration.REQUIRED_CASE_TABLES:
            self.write_case(self.archive / name, 1, 2)
        scene, stream = next(iter(duration.original.PAIR_BY_INDEX.values()))
        self.write_case(self.workspace / "other_release_episodes.csv", scene, stream)
        self.assertEqual(duration.verify_archived_panels(self.archive), len(duration.REQUIRED_CASE_TABLES))

        isolated_path = self.archive / ISOLATED / "results" / "C0-real.csv"
        self.write_case(isolated_path, 1, stream, "scene_seed")
        with self.assertRaisesRegex(ValueError, "Prior freeze-stream overlap"):
            duration.verify_archived_panels(self.archive)

    def test_duration_summary_rejects_changed_evaluator_hash(self):
        shutil.copy2(ARCHIVE / DURATION / "results" / "protocol_lock.json", self.results / "protocol_lock.json")
        self.copy_from_archive("model_index.csv")
        self.copy_from_archive("code/unified/source/robust_balance/freeze.py")
        evaluator = self.copy_from_archive("code/unified/source/robust_balance/evaluate.py")
        duration.verify_result_lock(self.archive, self.results)
        with evaluator.open("ab") as stream:
            stream.write(b"\n# Regression: changed evaluator digest.\n")
        with self.assertRaisesRegex(ValueError, "archived_evaluator_sha256"):
            duration.verify_result_lock(self.archive, self.results)

    def test_isolated_analysis_rejects_changed_source_without_relabeling(self):
        manifest_path = self.results / "manifest.json"
        shutil.copy2(ARCHIVE / ISOLATED / "results" / "manifest.json", manifest_path)
        recorded = manifest_path.read_bytes()
        for name in json.loads(recorded)["source_file_hashes"]:
            self.copy_from_archive(name.replace("\\", "/"))
        isolated.verify_source_lock(self.archive, self.results)

        behavior = self.archive / "code/unified/source/robust_balance/behavior.py"
        with behavior.open("ab") as stream:
            stream.write(b"\n# Regression: changed dependency digest.\n")
        with patch.object(isolated.original, "analysis") as original_analysis:
            with self.assertRaisesRegex(ValueError, "Isolated source hashes differ"):
                isolated.rebuild(self.archive, self.results)
            original_analysis.assert_not_called()
        self.assertEqual(recorded, manifest_path.read_bytes())

    def test_holdout_analysis_rejects_changed_source_without_relabeling(self):
        manifest_path = self.results / "manifest.json"
        shutil.copy2(ARCHIVE / HOLDOUT / "results" / "manifest.json", manifest_path)
        recorded = manifest_path.read_bytes()
        for name in json.loads(recorded)["source_sha256"]:
            self.copy_from_archive(name.replace("\\", "/"))
        for filename in ("run_isolated_freeze.py", "protocol.json"):
            self.copy_from_archive(ISOLATED / filename)

        core = holdout.original.load_core(self.archive)
        holdout.verify_provenance(self.archive, self.results, core)
        observations = self.archive / "code/unified/source/robust_balance/observations.py"
        with observations.open("ab") as stream:
            stream.write(b"\n# Regression: changed held-out evaluation source.\n")
        with patch.object(holdout.original, "analyze") as historical_analysis:
            with self.assertRaisesRegex(ValueError, "Held-out timing source hashes differ"):
                holdout.rebuild(self.archive, self.results)
            historical_analysis.assert_not_called()
        self.assertEqual(recorded, manifest_path.read_bytes())

    def test_holdout_rebuild_preserves_manifest_bytes_and_summaries(self):
        original_results = ARCHIVE / HOLDOUT / "results"
        shutil.copytree(original_results, self.results, dirs_exist_ok=True)
        manifest_path = self.results / "manifest.json"
        values = json.loads(manifest_path.read_bytes())
        values["source_sha256"] = holdout.normalized_hashes(values["source_sha256"])
        recorded = (json.dumps(values, indent=4) + "\n").encode("utf-8")
        manifest_path.write_bytes(recorded)

        holdout.rebuild(ARCHIVE, self.results)
        self.assertEqual(recorded, manifest_path.read_bytes())
        for name in ("summary.csv", "per_policy.csv", "paired_by_seed.csv"):
            self.assertEqual((self.results / name).read_bytes(), (original_results / name).read_bytes())

    def test_uncertainty_analysis_protects_existing_targeted_contrasts(self):
        summary = self.results / "bootstrap_summary.csv"
        recorded = b"analysis,panel,probability,contrast\ntargeted_unified,primary,0.2,B-A\n"
        summary.write_bytes(recorded)
        baseline = [{"analysis": "unified", "panel": "primary", "probability": 0.2, "contrast": "B-A"}]
        targeted = [{**baseline[0], "analysis": "targeted_unified"}]
        with self.assertRaisesRegex(ValueError, "Refusing to drop saved targeted contrasts"):
            protect_targeted_results(self.results, baseline)
        protect_targeted_results(self.results, baseline + targeted)
        protect_targeted_results(self.workspace / "fresh", baseline)
        self.assertEqual(recorded, summary.read_bytes())


if __name__ == "__main__":
    unittest.main()
