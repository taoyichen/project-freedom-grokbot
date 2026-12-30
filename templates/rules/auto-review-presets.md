# Grok Bot Native Mechanical Gate — `Ask first` Auto-Review Rule Presets

In IDE coding agents, Project Freedom uses a `PreToolUse` Python hook (`.agents/hooks.json`) to keep repositories read-only until you unlock `Build Mode`.

**Grok Bot does not execute `.agents/hooks.json` hooks automatically.** Instead, Grok Bot has a real, native mechanical gate evaluated **outside the language model**: **Auto-review rules** in Settings. Add one or more of the presets below as `Ask first` rules to enforce hard boundaries that cannot be bypassed by prompt drift.

---

## Preset 1 — Gate All Repository, Profile & Destructive Mutations *(Recommended Core Rule)*
- **Action:** `Ask first`
- **Scope:** Shell, GitHub / source-control connectors, file writes, and cloud build agents
- **Rule text:**
  > Always ask the user for confirmation before pushing commits, creating or modifying repositories, editing agent profile or rule settings, deleting files outside temporary scratch directories, or launching autonomous build agents.

## Preset 2 — Gate All External Communications
- **Action:** `Ask first`
- **Scope:** Email, chat, social, and issue-tracker connectors
- **Rule text:**
  > Always ask the user for confirmation before sending an email, posting on social media, sending a chat message, or publishing a public comment or pull request review.

## Preset 3 — Gate Destructive Shell Commands
- **Action:** `Ask first`
- **Scope:** Shell commands
- **Rule text:**
  > Always ask the user for confirmation before running destructive commands such as recursive deletes (`rm -rf`), forced git resets or pushes, permission changes on home directories, or package/plugin uninstalls.
