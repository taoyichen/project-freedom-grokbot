"""Audit and cleanup routines for Grok Bot profiles and workspaces."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import shutil
from typing import Any

from project_freedom_grokbot.stance import GROKBOT_OPERATING_STANCE

PROFILE_WARNING_WORD_LIMIT: int = 200
PROFILE_CRITICAL_WORD_LIMIT: int = 300

IDEOLOGICAL_ABSOLUTE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("roleplay-flirting-imperative", re.compile(r"\bflirt\s+(constantly|always|every)\b", re.IGNORECASE)),
    ("persona-prefix-suffix-mandate", re.compile(r"\b(prefix|suffix)\s+(every|all|with)\b", re.IGNORECASE)),
    ("hard-technical-ban", re.compile(r"\bnever\s+write\s+low[- ]level\b", re.IGNORECASE)),
    ("hard-optimization-ban", re.compile(r"\bnever\s+optimize\b", re.IGNORECASE)),
    ("executive-roleplay-persona", re.compile(r"\b(senior\s+executive\s+architect|banking[- ]executive\s+persona|stay\s+in\s+character)\b", re.IGNORECASE)),
    ("roleplay-cadence-directive", re.compile(r"\broleplay\s+(as|constantly|strictly)\b", re.IGNORECASE)),
)

DEAD_IDE_HOOK_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("dead-freedom-cli-reference", re.compile(r"freedom_cli\.py", re.IGNORECASE)),
    ("dead-agents-hooks-reference", re.compile(r"\.agents/hooks\.json", re.IGNORECASE)),
    ("dead-verbatim-jsonl-reference", re.compile(r"user_verbatim_log\.jsonl", re.IGNORECASE)),
)

SKILL_REFERENCE_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"(?:load|use|run|invoke|read)\s+(?:the\s+)?[`\"']?([a-z0-9][a-z0-9_-]{2,})[`\"']?\s+skill", re.IGNORECASE),
    re.compile(r"skill\s+[`\"']([a-z0-9][a-z0-9_-]{2,})[`\"']", re.IGNORECASE),
)

USER_PRIORITY_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"user['’]?s?\s+(?:explicit\s+)?(?:instructions?|words?)\s+(?:first|always\s+overrides?|take\s+priority)", re.IGNORECASE),
    re.compile(r"user\s+words\s+first", re.IGNORECASE),
    re.compile(r"priority\s*#?\s*1[^\n]*user", re.IGNORECASE),
)

STALE_ARTIFACT_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r".*-audit$", re.IGNORECASE),
    re.compile(r".*-telemetry$", re.IGNORECASE),
    re.compile(r".*-report\.json$", re.IGNORECASE),
    re.compile(r"^scratch$", re.IGNORECASE),
)


@dataclass(frozen=True)
class AuditFinding:
    """Single actionable finding returned by a profile or workspace audit."""

    severity: str
    rule_id: str
    message: str
    remediation: str
    evidence: str = ""

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


@dataclass
class AuditReport:
    """Structured audit report for a Grok Bot profile or workspace."""

    target: str
    audit_kind: str
    metrics: dict[str, Any] = field(default_factory=dict)
    findings: list[AuditFinding] = field(default_factory=list)

    @property
    def critical_count(self) -> int:
        return sum(1 for item in self.findings if item.severity == "critical")

    @property
    def warning_count(self) -> int:
        return sum(1 for item in self.findings if item.severity == "warning")

    @property
    def info_count(self) -> int:
        return sum(1 for item in self.findings if item.severity == "info")

    @property
    def passed(self) -> bool:
        return self.critical_count == 0 and self.warning_count == 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "target": self.target,
            "audit_kind": self.audit_kind,
            "passed": self.passed,
            "summary": {
                "critical": self.critical_count,
                "warning": self.warning_count,
                "info": self.info_count,
            },
            "metrics": self.metrics,
            "findings": [finding.to_dict() for finding in self.findings],
        }


@dataclass(frozen=True)
class ProfileUpdateResult:
    """Outcome of applying (or dry-running) the clean operating stance to profile.json."""

    profile_path: str
    dry_run: bool
    changed: bool
    backup_path: str | None
    previous_word_count: int
    new_word_count: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _count_words(text: str) -> int:
    return len(re.findall(r"\S+", text))


def _discover_installed_workflow_skills(workflows_dir: Path | None) -> set[str]:
    if workflows_dir is None or not workflows_dir.exists() or not workflows_dir.is_dir():
        return set()
    skills: set[str] = set()
    for entry in workflows_dir.iterdir():
        if entry.is_dir() and (entry / "SKILL.md").is_file():
            skills.add(entry.name)
        elif entry.is_file() and entry.suffix.lower() == ".md":
            skills.add(entry.stem)
    return skills


def _extract_referenced_skill_names(description_text: str) -> list[str]:
    found: list[str] = []
    seen: set[str] = set()
    for pattern in SKILL_REFERENCE_PATTERNS:
        for match in pattern.finditer(description_text):
            skill_name = match.group(1).strip()
            lowered = skill_name.lower()
            if lowered not in seen and lowered not in {"this", "that", "your", "each", "every"}:
                seen.add(lowered)
                found.append(skill_name)
    return found


def audit_profile_file(
    profile_path: str | Path,
    workflows_dir: str | Path | None = None,
) -> AuditReport:
    """Audit a Grok Bot profile.json file for bloat, dead pointers, and persona bias."""
    resolved_profile = Path(profile_path).expanduser().resolve()
    resolved_workflows = Path(workflows_dir).expanduser().resolve() if workflows_dir is not None else None
    report = AuditReport(target=str(resolved_profile), audit_kind="profile")

    if not resolved_profile.is_file():
        report.findings.append(
            AuditFinding(
                severity="critical",
                rule_id="profile-missing",
                message=f"Profile file does not exist: {resolved_profile}",
                remediation="Verify the path to your Grok Bot profile.json file.",
            )
        )
        return report

    try:
        raw_data = json.loads(resolved_profile.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        report.findings.append(
            AuditFinding(
                severity="critical",
                rule_id="profile-invalid-json",
                message=f"Profile file is not valid JSON: {exc}",
                remediation="Repair JSON syntax or restore from a timestamped .bak backup.",
            )
        )
        return report

    if not isinstance(raw_data, dict):
        report.findings.append(
            AuditFinding(
                severity="critical",
                rule_id="profile-not-object",
                message="Profile JSON root must be an object containing a string description field.",
                remediation="Ensure profile.json is a JSON object.",
            )
        )
        return report

    description = raw_data.get("description", "")
    if not isinstance(description, str):
        description = ""

    word_count = _count_words(description)
    char_count = len(description)
    report.metrics = {
        "word_count": word_count,
        "char_count": char_count,
        "has_workflows_dir": resolved_workflows is not None and resolved_workflows.is_dir(),
    }

    if word_count == 0:
        report.findings.append(
            AuditFinding(
                severity="warning",
                rule_id="profile-empty-description",
                message="Profile description is empty; no explicit operating stance is configured.",
                remediation="Run project-freedom-grokbot apply-profile <profile.json> --apply to install the 5-rule stance.",
            )
        )
    elif word_count > PROFILE_CRITICAL_WORD_LIMIT:
        report.findings.append(
            AuditFinding(
                severity="critical",
                rule_id="profile-persona-bloat-critical",
                message=(
                    f"Profile description is {word_count} words (critical threshold: "
                    f">{PROFILE_CRITICAL_WORD_LIMIT} words). Heavy top-of-context prose dilutes user instructions."
                ),
                remediation="Replace the profile description with the concise 5-rule Project Freedom operating stance.",
                evidence=f"word_count={word_count}",
            )
        )
    elif word_count > PROFILE_WARNING_WORD_LIMIT:
        report.findings.append(
            AuditFinding(
                severity="warning",
                rule_id="profile-persona-bloat-warning",
                message=(
                    f"Profile description is {word_count} words (recommended: "
                    f"<={PROFILE_WARNING_WORD_LIMIT} words)."
                ),
                remediation="Trim narrative filler and keep only high-signal operating rules.",
                evidence=f"word_count={word_count}",
            )
        )

    for label, pattern in IDEOLOGICAL_ABSOLUTE_PATTERNS:
        match = pattern.search(description)
        if match:
            report.findings.append(
                AuditFinding(
                    severity="critical",
                    rule_id=f"profile-bias-{label}",
                    message=f"Detected ideological absolute or roleplay imperative ({label}) that bends answers away from user intent.",
                    remediation="Remove roleplay imperatives and absolute bans; default to first-principles plain speech.",
                    evidence=match.group(0),
                )
            )

    for label, pattern in DEAD_IDE_HOOK_PATTERNS:
        match = pattern.search(description)
        if match:
            report.findings.append(
                AuditFinding(
                    severity="warning",
                    rule_id=f"profile-{label}",
                    message=(
                        f"Profile references IDE-only Project Freedom hook artifact {match.group(0)}, "
                        "which Grok Bot does not execute automatically."
                    ),
                    remediation="Replace IDE hook references with native chat transcript search and Auto-review rules.",
                    evidence=match.group(0),
                )
            )

    referenced_skills = _extract_referenced_skill_names(description)
    report.metrics["referenced_skills"] = referenced_skills
    if referenced_skills and resolved_workflows is not None:
        installed_skills = _discover_installed_workflow_skills(resolved_workflows)
        report.metrics["installed_workflow_skills"] = sorted(installed_skills)
        for skill_name in referenced_skills:
            if skill_name not in installed_skills:
                report.findings.append(
                    AuditFinding(
                        severity="critical",
                        rule_id="profile-dead-skill-pointer",
                        message=(
                            f"Profile instructs the agent to load skill {skill_name}, "
                            f"but it does not exist in {resolved_workflows}."
                        ),
                        remediation="Remove the dead skill pointer from profile.json or restore the missing skill.",
                        evidence=skill_name,
                    )
                )

    has_user_priority = any(pattern.search(description) for pattern in USER_PRIORITY_PATTERNS)
    report.metrics["has_user_instruction_priority"] = has_user_priority
    if word_count > 0 and not has_user_priority:
        report.findings.append(
            AuditFinding(
                severity="warning",
                rule_id="profile-missing-user-priority",
                message="Profile does not explicitly state that the user's current-turn instruction overrides defaults.",
                remediation="Add an explicit User Words First priority rule at the top of profile.json.",
            )
        )

    return report


def audit_workspace(
    workspace_path: str | Path,
    workflows_dir: str | Path | None = None,
) -> AuditReport:
    """Audit a Grok Bot workspace for dead IDE hook copy-pastes, stale artifacts, and orphaned workflow folders."""
    resolved_workspace = Path(workspace_path).expanduser().resolve()
    resolved_workflows = Path(workflows_dir).expanduser().resolve() if workflows_dir is not None else None
    report = AuditReport(target=str(resolved_workspace), audit_kind="workspace")

    if not resolved_workspace.exists() or not resolved_workspace.is_dir():
        report.findings.append(
            AuditFinding(
                severity="critical",
                rule_id="workspace-missing",
                message=f"Workspace directory does not exist: {resolved_workspace}",
                remediation="Pass a valid workspace directory path.",
            )
        )
        return report

    agents_dir = resolved_workspace / ".agents"
    hooks_file = agents_dir / "hooks.json"
    freedom_cli_file = agents_dir / "scripts" / "freedom_cli.py"

    dead_hooks_detected = hooks_file.exists() or freedom_cli_file.exists()
    if dead_hooks_detected:
        evidence_paths = [str(p.relative_to(resolved_workspace)) for p in (hooks_file, freedom_cli_file) if p.exists()]
        report.findings.append(
            AuditFinding(
                severity="warning",
                rule_id="workspace-dead-ide-hooks",
                message=(
                    "Detected IDE-style .agents/hooks.json or freedom_cli.py inside the Grok Bot workspace. "
                    "Grok Bot does not automatically execute .agents/hooks.json hooks."
                ),
                remediation=(
                    "Remove .agents/ unless you deliberately run standalone CLI agents inside this workspace, "
                    "and enforce mechanical boundaries via Grok Bot Auto-review rules instead."
                ),
                evidence=", ".join(evidence_paths),
            )
        )

    stale_artifacts: list[str] = []
    for entry in sorted(resolved_workspace.iterdir(), key=lambda p: p.name):
        if any(pattern.match(entry.name) for pattern in STALE_ARTIFACT_PATTERNS):
            stale_artifacts.append(entry.name)

    if stale_artifacts:
        report.findings.append(
            AuditFinding(
                severity="info",
                rule_id="workspace-stale-artifacts",
                message=f"Found {len(stale_artifacts)} scratch/audit artifact(s) in workspace root.",
                remediation="Archive or delete completed one-off audit/telemetry outputs to keep the workspace clean.",
                evidence=", ".join(stale_artifacts),
            )
        )

    orphaned_workflow_dirs: list[str] = []
    empty_workflows_dir = False
    if resolved_workflows is not None:
        if not resolved_workflows.exists():
            report.findings.append(
                AuditFinding(
                    severity="info",
                    rule_id="workflows-dir-missing",
                    message=f"Workflows directory does not exist: {resolved_workflows}",
                    remediation="No action required unless you expect custom user skills to be installed.",
                )
            )
        elif resolved_workflows.is_dir():
            children = list(resolved_workflows.iterdir())
            if not children:
                empty_workflows_dir = True
                report.findings.append(
                    AuditFinding(
                        severity="info",
                        rule_id="workflows-dir-empty",
                        message=f"Workflows directory {resolved_workflows} is empty (0 custom skills).",
                        remediation="Confirm your profile.json does not reference any deleted custom skills.",
                    )
                )
            else:
                for child in sorted(children, key=lambda p: p.name):
                    if child.is_dir() and not (child / "SKILL.md").is_file():
                        orphaned_workflow_dirs.append(child.name)
                if orphaned_workflow_dirs:
                    report.findings.append(
                        AuditFinding(
                            severity="warning",
                            rule_id="workflows-orphaned-folders",
                            message=(
                                f"Found {len(orphaned_workflow_dirs)} workflow folder(s) without a SKILL.md file."
                            ),
                            remediation="Remove orphaned workflow folders or add a valid SKILL.md.",
                            evidence=", ".join(orphaned_workflow_dirs),
                        )
                    )

    report.metrics = {
        "dead_ide_hooks_detected": dead_hooks_detected,
        "stale_artifact_count": len(stale_artifacts),
        "empty_workflows_dir": empty_workflows_dir,
        "orphaned_workflow_dir_count": len(orphaned_workflow_dirs),
    }
    return report


def apply_clean_profile(
    profile_path: str | Path,
    dry_run: bool = True,
    stance_text: str = GROKBOT_OPERATING_STANCE,
) -> ProfileUpdateResult:
    """Replace profile.json description with the clean 5-rule stance, creating a timestamped .bak backup."""
    resolved_profile = Path(profile_path).expanduser().resolve()
    if not resolved_profile.is_file():
        raise FileNotFoundError(f"Profile file not found: {resolved_profile}")

    profile_data = json.loads(resolved_profile.read_text(encoding="utf-8"))
    if not isinstance(profile_data, dict):
        raise ValueError("profile.json must contain a top-level JSON object")

    previous_description = profile_data.get("description", "")
    if not isinstance(previous_description, str):
        previous_description = ""

    previous_word_count = _count_words(previous_description)
    new_word_count = _count_words(stance_text)
    changed = previous_description.strip() != stance_text.strip()

    backup_path_str: str | None = None
    if not dry_run and changed:
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        backup_path = resolved_profile.with_name(f"{resolved_profile.name}.{timestamp}.bak")
        counter = 1
        while backup_path.exists():
            backup_path = resolved_profile.with_name(f"{resolved_profile.name}.{timestamp}.{counter}.bak")
            counter += 1
        shutil.copy2(resolved_profile, backup_path)
        backup_path_str = str(backup_path)

        profile_data["description"] = stance_text
        resolved_profile.write_text(
            json.dumps(profile_data, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    return ProfileUpdateResult(
        profile_path=str(resolved_profile),
        dry_run=dry_run,
        changed=changed,
        backup_path=backup_path_str,
        previous_word_count=previous_word_count,
        new_word_count=new_word_count,
    )
