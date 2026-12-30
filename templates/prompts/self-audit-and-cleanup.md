# Copy-Paste Prompts: Full Grok Bot Self-Audit & Cleanup

Paste these prompts directly into your Grok Bot chat to run the exact end-to-end audit and cleanup workflow without writing code by hand.

---

## Prompt 1 — Full Configuration & Bloat Audit (Read-Only)

```text
Run a read-only self-audit of your current configuration and report every real issue with evidence:
1. Profile description: word count, any roleplay/persona imperatives, ideological absolutes, competing directives, or references to skills/files that no longer exist.
2. Durable memory: total count, any noisy one-off scraps, superseded facts, or truncated entries.
3. Installed plugins & connectors: list all installed third-party plugin packs grouped by category, showing skill count and any duplicate connectors.
4. Workspace: check for dead IDE copy-pastes (such as .agents/hooks.json that Grok Bot does not execute) and stale one-off audit artifacts.
Do not mutate anything yet—just give me the honest report.
```

---

## Prompt 2 — Prune Noisy Durable Memory & Unused Plugin Packs

```text
Clean up the noise we just found:
1. Delete the stale, truncated, and one-off durable memory entries we identified, keeping only clean core identity facts and deliberate standing behavior rules.
2. Uninstall the unused third-party plugin packs I name below: <LIST PLUGIN NAMES HERE>.
3. Confirm the final durable memory count and active plugin list afterward.
```

---

## Prompt 3 — Install Grok-Bot-Native Project Freedom (Zero Dead Copy-Paste)

```text
Install Project Freedom natively for the actual Grok Bot runtime:
1. Replace my agent profile description with the 5-rule Grok-Bot-native Project Freedom operating stance (User Words First / Zero Persona Theater, Voice-to-Text Phonetic Listening, Zero Dark Corners Rocket Rule, Dialogue Before Mutation, Native Verbatim Recall & Deliberate Pinning).
2. Remove any unused IDE .agents/hooks.json copy-paste from /workspace.
3. Propose an "Ask first" Auto-review rule so repository mutations, profile edits, and destructive commands require explicit approval outside the language model.
```
