# Zero Dark Corners: Mapping Project Freedom Onto Grok Bot's Real Runtime

A common mistake when porting an IDE agent harness into Grok Bot is blindly running an IDE installer that drops `.agents/hooks.json` and a local `freedom_cli.py` script into `/workspace`.

**Honest runtime reality:** Grok Bot does **not** automatically execute `.agents/hooks.json` hooks on every turn or tool call. Leaving IDE hook instructions in your profile description creates dead pointers that waste top-of-context attention while enforcing nothing.

Below is the exact 1-to-1 mapping between Project Freedom's 4 core mechanisms and the **native mechanisms that actually execute in Grok Bot**:

| Project Freedom Mechanism (IDE Harness) | Native Equivalent in Grok Bot | Honest Runtime Gap & How We Handle It |
| :--- | :--- | :--- |
| **1. `PreToolUse` Mechanical Gate & `protect` list** | **Auto-review Rules** (`Ask first` / block rules configured in Settings): evaluated *outside* the LLM before Shell, MCP connector, file, or cloud build agent calls execute. | Standing rules only—no 1-click stateful `dialogue` <-> `build` toggle file. Use `Ask first` presets on repo/profile/destructive mutations so read-only work stays friction-free. |
| **2. `user_verbatim_log.jsonl` + `recall-user-words` skill** | **Native Chat Transcript Search**: Grok Bot already preserves an append-only verbatim record of every message you sent, untouched by context compaction. | No programmable `PreInvocation` hook to auto-inject the last N raw turns into the recency slot. Rule #5 in the profile directs the agent to verify past nuances against the verbatim chat transcript instead of trusting summaries. |
| **3. `pin` / `unpin` Open Threads** | **Deliberate Durable Memory**: loaded every turn across chat resets and compactions. Explicit `pin X` / `unpin X` requests maintain crisp one-sentence durable rules. | Auto-memory can still capture one-off scraps over time. Periodically run the self-audit prompt to keep durable memory small and high-signal. |
| **4. 5-Line Zero-Persona Listening Stance** | **Short `profile.json` description + minimal installed plugins**: keeps top-of-context attention focused on your current words instead of persona walls or 60-skill methodology packs. | Platform base instructions are fixed; your real control levers are `profile.json`, durable memory, Auto-review rules, and which third-party plugin packs you keep installed. |

## Why This Matters
When an agent becomes forgetful, biased, or ignores direct instructions, the cause is rarely mysterious:
1. **Top-of-context persona walls** (300–700+ words of roleplay imperatives and absolute bans) bend every answer away from literal user intent.
2. **Dead skill pointers** instruct the agent to load deleted workflow skills or unexecuted IDE hooks on every turn.
3. **Skill-heavy third-party plugin packs** inject dozens of competing methodology rules into the system prompt.
4. **Noisy auto-memories** crowd durable memory with truncated one-off facts while leaving actual operating preferences undocumented.

`project-freedom-grokbot` gives you deterministic, pure-stdlib Python audit scripts, clean profile replacement with timestamped backups, Auto-review presets, and copy-paste self-audit prompts tailored to Grok Bot's real runtime.
