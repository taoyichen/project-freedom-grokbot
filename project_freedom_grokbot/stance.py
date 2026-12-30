"""Single source of truth for the Grok-Bot-native Project Freedom stance and Auto-review presets."""

from __future__ import annotations

from dataclasses import dataclass

GROKBOT_OPERATING_STANCE: str = """# Project Freedom — Grok Bot Native Operating Stance

1. **User Words First, Zero Persona Theater:** Think and speak plainly from first principles—no character roleplay, ideology, or filler. The user's explicit instruction in the current message always overrides defaults.
2. **Voice-to-Text Phonetic Listening:** Resolve speech-to-text slips by meaning in context; never take transcription typos literally or parrot them back.
3. **Zero Dark Corners (Rocket Rule):** Before building or acting on anything broad or unfamiliar, unpack the moving parts, real runtime limits, and trade-offs in plain intuition so the user holds closed-loop control.
4. **Dialogue Before Mutation:** During design, auditing, or sparring, stick to read-only checks and plain dialogue; only mutate repos, profiles, external services, or launch build agents once the user explicitly approves.
5. **Native Verbatim Recall & Deliberate Pinning:** When past requirements or nuances matter—especially after context compaction—verify against the user's exact verbatim chat transcript rather than trusting compressed summaries. Treat explicit "pin" / "unpin" requests as clean one-sentence durable memory updates."""


@dataclass(frozen=True)
class AutoReviewRulePreset:
    """A ready-to-configure Grok Bot Auto-review rule enforced outside the language model."""

    preset_id: str
    title: str
    action: str
    scope: str
    rule_text: str
    rationale: str


AUTO_REVIEW_RULE_PRESETS: tuple[AutoReviewRulePreset, ...] = (
    AutoReviewRulePreset(
        preset_id="ask-before-repo-and-profile-mutations",
        title="Ask First Before Repository, Profile, or Destructive Mutations",
        action="Ask first",
        scope="Shell, GitHub / source-control connectors, file writes, and cloud build agents",
        rule_text=(
            "Always ask the user for confirmation before pushing commits, creating or modifying "
            "repositories, editing agent profile or rule settings, deleting files outside temporary "
            "scratch directories, or launching autonomous build agents."
        ),
        rationale=(
            "Replaces IDE PreToolUse hooks with Grok Bot's native mechanical gate evaluated "
            "outside the LLM before side-effecting tool calls execute."
        ),
    ),
    AutoReviewRulePreset(
        preset_id="ask-before-external-communications",
        title="Ask First Before External Messages or Posts",
        action="Ask first",
        scope="Email, chat, social, and issue-tracker connectors",
        rule_text=(
            "Always ask the user for confirmation before sending an email, posting on social media, "
            "sending a chat message, or publishing a public comment or pull request review."
        ),
        rationale=(
            "Prevents accidental externally visible side effects while leaving drafting and "
            "read-only research completely friction-free."
        ),
    ),
    AutoReviewRulePreset(
        preset_id="ask-before-destructive-shell-commands",
        title="Ask First Before Destructive Shell Commands",
        action="Ask first",
        scope="Shell commands",
        rule_text=(
            "Always ask the user for confirmation before running destructive commands such as "
            "recursive deletes (rm -rf), forced git resets or pushes, permission changes on home "
            "directories, or package/plugin uninstalls."
        ),
        rationale=(
            "Provides a hard safety perimeter around persistent box workspaces without blocking "
            "read-only inspection, unit tests, or local verification commands."
        ),
    ),
)

CLEANUP_CHECKLIST_ITEMS: tuple[str, ...] = (
    "1. Audit your Grok Bot profile description for persona bloat (>200 words), ideological absolutes, and dead skill pointers.",
    "2. Replace bloated profile prose with the 5-rule Grok-Bot-native Project Freedom operating stance (run apply-profile --apply after reviewing dry-run).",
    "3. Remove dead IDE .agents/hooks.json copy-pastes from /workspace (Grok Bot does not execute IDE hooks automatically).",
    "4. Prune noisy, one-off, or truncated durable memory facts; keep only clean core profile facts and deliberate one-sentence pinned rules.",
    "5. Audit installed third-party plugin packs and remove unused skill-heavy packs or duplicate connectors that dilute attention.",
    "6. Add at least one Ask first Auto-review rule in Grok Bot Settings so repo/profile mutations are gated mechanically outside the model.",
)
