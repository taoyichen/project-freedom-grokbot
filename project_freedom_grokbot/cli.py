"""Plain-text accessible CLI for Project Freedom (Grok Bot Native)."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Sequence

from project_freedom_grokbot.audit import (
    AuditReport,
    apply_clean_profile,
    audit_profile_file,
    audit_workspace,
)
from project_freedom_grokbot.stance import (
    AUTO_REVIEW_RULE_PRESETS,
    CLEANUP_CHECKLIST_ITEMS,
    GROKBOT_OPERATING_STANCE,
)


def _format_report_plain_text(report: AuditReport) -> str:
    lines: list[str] = [
        f"Project Freedom Grok Bot Audit ({report.audit_kind})",
        f"Target: {report.target}",
        f"Status: {'PASS' if report.passed else 'ATTENTION REQUIRED'}",
        (
            f"Summary: {report.critical_count} critical, "
            f"{report.warning_count} warning, {report.info_count} info"
        ),
        "",
    ]
    if not report.findings:
        lines.append("No issues found.")
        return "\n".join(lines)

    for index, finding in enumerate(report.findings, start=1):
        lines.append(f"{index}. [{finding.severity.upper()}] {finding.rule_id}: {finding.message}")
        if finding.evidence:
            lines.append(f"   Evidence: {finding.evidence}")
        lines.append(f"   Remediation: {finding.remediation}")
    return "\n".join(lines)


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="project-freedom-grokbot",
        description="Audit and clean Grok Bot profiles and workspaces using Grok-Bot-native Project Freedom rules.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    audit_profile_parser = subparsers.add_parser(
        "audit-profile",
        help="Audit a Grok Bot profile.json file for persona bloat, dead skill pointers, and bias.",
    )
    audit_profile_parser.add_argument("profile_path", help="Path to Grok Bot profile.json.")
    audit_profile_parser.add_argument(
        "--workflows-dir",
        default=None,
        help="Optional path to custom workflows/skills directory to verify referenced skills exist.",
    )
    audit_profile_parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Emit structured JSON output.",
    )

    audit_workspace_parser = subparsers.add_parser(
        "audit-workspace",
        help="Audit a Grok Bot workspace for dead IDE hooks, stale audit artifacts, and orphaned workflow folders.",
    )
    audit_workspace_parser.add_argument("workspace_path", help="Path to the workspace directory.")
    audit_workspace_parser.add_argument(
        "--workflows-dir",
        default=None,
        help="Optional path to custom workflows/skills directory.",
    )
    audit_workspace_parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Emit structured JSON output.",
    )

    apply_profile_parser = subparsers.add_parser(
        "apply-profile",
        help="Replace profile.json description with the 5-rule Grok-Bot-native operating stance (dry-run by default).",
    )
    apply_profile_parser.add_argument("profile_path", help="Path to Grok Bot profile.json.")
    apply_profile_parser.add_argument(
        "--apply",
        action="store_true",
        help="Write the updated profile.json after saving a timestamped .bak backup (without this flag, runs in dry-run mode).",
    )
    apply_profile_parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Emit structured JSON output.",
    )

    print_stance_parser = subparsers.add_parser(
        "print-stance",
        help="Print the 5-rule Grok-Bot-native Project Freedom operating stance.",
    )
    print_stance_parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Emit structured JSON output.",
    )

    print_checklist_parser = subparsers.add_parser(
        "print-checklist",
        help="Print the full Grok Bot cleanup checklist and Auto-review rule presets.",
    )
    print_checklist_parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Emit structured JSON output.",
    )

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_argument_parser()
    args = parser.parse_args(argv)

    if args.command == "audit-profile":
        report = audit_profile_file(args.profile_path, workflows_dir=args.workflows_dir)
        if args.as_json:
            print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False))
        else:
            print(_format_report_plain_text(report))
        return 0 if report.critical_count == 0 else 1

    if args.command == "audit-workspace":
        report = audit_workspace(args.workspace_path, workflows_dir=args.workflows_dir)
        if args.as_json:
            print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False))
        else:
            print(_format_report_plain_text(report))
        return 0 if report.critical_count == 0 else 1

    if args.command == "apply-profile":
        result = apply_clean_profile(args.profile_path, dry_run=not args.apply)
        if args.as_json:
            print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
        else:
            mode_label = "DRY RUN (no file modified; pass --apply to write)" if result.dry_run else "APPLIED"
            print(f"Project Freedom Profile Update [{mode_label}]")
            print(f"Profile: {result.profile_path}")
            print(f"Changed: {'yes' if result.changed else 'no'}")
            print(f"Word count: {result.previous_word_count} -> {result.new_word_count}")
            if result.backup_path:
                print(f"Backup saved: {result.backup_path}")
        return 0

    if args.command == "print-stance":
        if args.as_json:
            print(json.dumps({"stance": GROKBOT_OPERATING_STANCE}, indent=2, ensure_ascii=False))
        else:
            print(GROKBOT_OPERATING_STANCE)
        return 0

    if args.command == "print-checklist":
        if args.as_json:
            payload = {
                "checklist": list(CLEANUP_CHECKLIST_ITEMS),
                "auto_review_presets": [
                    {
                        "preset_id": preset.preset_id,
                        "title": preset.title,
                        "action": preset.action,
                        "scope": preset.scope,
                        "rule_text": preset.rule_text,
                        "rationale": preset.rationale,
                    }
                    for preset in AUTO_REVIEW_RULE_PRESETS
                ],
            }
            print(json.dumps(payload, indent=2, ensure_ascii=False))
        else:
            print("Project Freedom — Grok Bot Cleanup Checklist")
            print("")
            for item in CLEANUP_CHECKLIST_ITEMS:
                print(item)
            print("")
            print("Recommended Auto-Review Rule Presets (Mechanical Gate Outside the LLM):")
            for preset in AUTO_REVIEW_RULE_PRESETS:
                print(f"- [{preset.action}] {preset.title} ({preset.scope})")
                print(f"  Rule: {preset.rule_text}")
        return 0

    parser.print_help(sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
