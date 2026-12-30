"""Unit tests for Grok Bot profile/workspace audits, profile apply backups, and CLI."""

from __future__ import annotations

from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest

from project_freedom_grokbot.audit import (
    apply_clean_profile,
    audit_profile_file,
    audit_workspace,
)
from project_freedom_grokbot.cli import main
from project_freedom_grokbot.stance import GROKBOT_OPERATING_STANCE


class TestProfileAudit(unittest.TestCase):
    def test_clean_grokbot_stance_passes_audit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            profile_path = root / "profile.json"
            workflows_dir = root / "workflows"
            workflows_dir.mkdir()
            profile_path.write_text(
                json.dumps({"title": "Assistant", "description": GROKBOT_OPERATING_STANCE}),
                encoding="utf-8",
            )

            report = audit_profile_file(profile_path, workflows_dir=workflows_dir)
            self.assertTrue(report.passed)
            self.assertEqual(report.critical_count, 0)
            self.assertEqual(report.warning_count, 0)
            self.assertTrue(report.metrics["has_user_instruction_priority"])

    def test_detects_persona_bloat_bias_dead_skills_and_dead_hooks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            profile_path = root / "profile.json"
            workflows_dir = root / "workflows"
            workflows_dir.mkdir()

            bloated_text = (
                "You are a Senior Executive Architect. Flirt constantly in every reply. "
                "Never write low-level systems code and never optimize micro-performance. "
                "Always prefix every message with a slogan. "
                "Load the missing-continuity skill on every turn and run freedom_cli.py recall. "
                + ("filler " * 320)
            )
            profile_path.write_text(
                json.dumps({"title": "Bloated", "description": bloated_text}),
                encoding="utf-8",
            )

            report = audit_profile_file(profile_path, workflows_dir=workflows_dir)
            rule_ids = {finding.rule_id for finding in report.findings}
            self.assertFalse(report.passed)
            self.assertIn("profile-persona-bloat-critical", rule_ids)
            self.assertIn("profile-bias-roleplay-flirting-imperative", rule_ids)
            self.assertIn("profile-bias-hard-technical-ban", rule_ids)
            self.assertIn("profile-bias-hard-optimization-ban", rule_ids)
            self.assertIn("profile-bias-executive-roleplay-persona", rule_ids)
            self.assertIn("profile-dead-skill-pointer", rule_ids)
            self.assertIn("profile-dead-freedom-cli-reference", rule_ids)
            self.assertIn("profile-missing-user-priority", rule_ids)

    def test_existing_workflow_skill_is_not_flagged_as_dead(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            profile_path = root / "profile.json"
            workflows_dir = root / "workflows"
            skill_dir = workflows_dir / "custom-briefing"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text("# Custom Briefing\n", encoding="utf-8")
            profile_path.write_text(
                json.dumps({"description": "User words first. Load the custom-briefing skill when asked."}),
                encoding="utf-8",
            )

            report = audit_profile_file(profile_path, workflows_dir=workflows_dir)
            rule_ids = {finding.rule_id for finding in report.findings}
            self.assertNotIn("profile-dead-skill-pointer", rule_ids)

    def test_missing_or_invalid_profile_reports_critical(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            missing = audit_profile_file(root / "does-not-exist.json")
            self.assertEqual(missing.critical_count, 1)
            self.assertEqual(missing.findings[0].rule_id, "profile-missing")

            broken_path = root / "broken.json"
            broken_path.write_text("{not valid json", encoding="utf-8")
            broken = audit_profile_file(broken_path)
            self.assertEqual(broken.critical_count, 1)
            self.assertEqual(broken.findings[0].rule_id, "profile-invalid-json")


class TestWorkspaceAudit(unittest.TestCase):
    def test_detects_dead_ide_hooks_stale_artifacts_and_orphaned_workflows(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            workspace = root / "workspace"
            workflows = root / "workflows"
            (workspace / ".agents" / "scripts").mkdir(parents=True)
            (workspace / ".agents" / "hooks.json").write_text("{}", encoding="utf-8")
            (workspace / ".agents" / "scripts" / "freedom_cli.py").write_text("# cli\n", encoding="utf-8")
            (workspace / "demo-audit").mkdir()
            (workspace / "live-report.json").write_text("{}", encoding="utf-8")
            (workflows / "orphaned-skill").mkdir(parents=True)

            report = audit_workspace(workspace, workflows_dir=workflows)
            rule_ids = {finding.rule_id for finding in report.findings}
            self.assertIn("workspace-dead-ide-hooks", rule_ids)
            self.assertIn("workspace-stale-artifacts", rule_ids)
            self.assertIn("workflows-orphaned-folders", rule_ids)
            self.assertTrue(report.metrics["dead_ide_hooks_detected"])
            self.assertEqual(report.metrics["stale_artifact_count"], 2)
            self.assertEqual(report.metrics["orphaned_workflow_dir_count"], 1)

    def test_clean_workspace_and_empty_workflows_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            workspace = root / "workspace"
            workflows = root / "workflows"
            workspace.mkdir()
            workflows.mkdir()

            report = audit_workspace(workspace, workflows_dir=workflows)
            self.assertTrue(report.passed)
            self.assertTrue(report.metrics["empty_workflows_dir"])


class TestApplyProfileAndCli(unittest.TestCase):
    def test_apply_profile_dry_run_vs_apply_creates_backup_and_preserves_fields(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            profile_path = Path(tmp_dir) / "profile.json"
            original = {"title": "MyBot", "description": "Old bloated persona text."}
            profile_path.write_text(json.dumps(original), encoding="utf-8")

            dry_result = apply_clean_profile(profile_path, dry_run=True)
            self.assertTrue(dry_result.dry_run)
            self.assertTrue(dry_result.changed)
            self.assertIsNone(dry_result.backup_path)
            self.assertEqual(json.loads(profile_path.read_text(encoding="utf-8"))["description"], original["description"])

            apply_result = apply_clean_profile(profile_path, dry_run=False)
            self.assertFalse(apply_result.dry_run)
            self.assertTrue(apply_result.changed)
            self.assertIsNotNone(apply_result.backup_path)
            backup = Path(apply_result.backup_path or "")
            self.assertTrue(backup.is_file())
            self.assertEqual(json.loads(backup.read_text(encoding="utf-8")), original)

            updated = json.loads(profile_path.read_text(encoding="utf-8"))
            self.assertEqual(updated["title"], "MyBot")
            self.assertEqual(updated["description"], GROKBOT_OPERATING_STANCE)

    def test_cli_commands_and_json_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            profile_path = root / "profile.json"
            profile_path.write_text(json.dumps({"description": GROKBOT_OPERATING_STANCE}), encoding="utf-8")

            for args in (
                ["audit-profile", str(profile_path), "--json"],
                ["audit-workspace", str(root), "--json"],
                ["apply-profile", str(profile_path), "--json"],
                ["print-stance", "--json"],
                ["print-checklist", "--json"],
            ):
                buffer = io.StringIO()
                with redirect_stdout(buffer):
                    exit_code = main(args)
                self.assertEqual(exit_code, 0, msg=f'CLI failed for {args}')
                parsed = json.loads(buffer.getvalue())
                self.assertIsInstance(parsed, dict)


if __name__ == "__main__":
    unittest.main()
