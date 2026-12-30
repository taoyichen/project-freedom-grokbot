# Project Freedom for Grok Bot — Strip Persona Bloat, Kill Dead IDE Hooks & Take Back Control

**Audit, Clean, and Re-Align Your Grok Bot Setup in 60 Seconds — Zero Persona Theater, Zero Dead Copy-Paste Hooks, Mechanical `Ask first` Gates Outside the LLM. Pure Python 3 Stdlib. Zero Dependencies.**

Tired of a Grok Bot setup that turned forgetful, biased, and stubborn because of a 650-word persona wall, dead skill pointers, 60-skill third-party plugin bloat, noisy auto-memories, or copy-pasted IDE `.agents/hooks.json` files that Grok Bot never actually executes?

**Project Freedom for Grok Bot** packages the real cleanup scripts, audit checks, 5-rule Grok-Bot-native operating stance, and `Ask first` Auto-review presets built specifically for **Grok Bot's actual runtime**:
1. **Deterministic Profile & Workspace Audits:** Flags persona bloat (>200 / >300 words), ideological absolutes and roleplay imperatives, dead skill pointers, missing user-instruction priority, dead IDE `.agents/hooks.json` copy-pastes, and stale scratch artifacts.
2. **Safe 1-Command Profile Reset:** `apply-profile` runs in **dry-run mode by default**, creates a timestamped `.bak` backup when `--apply` is passed, and installs the crisp 5-rule Grok-Bot-native operating stance.
3. **Real Native Mechanisms (Zero Dark Corners):** Maps Project Freedom onto what Grok Bot genuinely executes—**Auto-review `Ask first` rules** outside the LLM, **native verbatim chat transcript search**, **deliberate one-sentence `pin`/`unpin` durable memory**, and a lean plugin surface.

---

## 1. Start Using Project Freedom for Grok Bot in 60 Seconds (Zero Dependencies)

No `pip install`. No API keys. No background servers. Runs on **100% Python 3 standard library** (`Python 3.9+`) on macOS, Linux, and Windows.

```bash
git clone https://github.com/taoyichen/project-freedom-grokbot.git
cd project-freedom-grokbot

# 1. Audit your Grok Bot profile.json for persona bloat, dead skill pointers & bias:
python3 -m project_freedom_grokbot.cli audit-profile /path/to/profile.json --workflows-dir /path/to/workflows

# 2. Audit your /workspace for dead IDE .agents/hooks.json copy-pastes & stale scratch artifacts:
python3 -m project_freedom_grokbot.cli audit-workspace /workspace --workflows-dir /path/to/workflows

# 3. Preview (dry-run) replacing your bloated profile description with the 5-rule native stance:
python3 -m project_freedom_grokbot.cli apply-profile /path/to/profile.json

# 4. Apply the clean stance (automatically saves a timestamped .bak backup first):
python3 -m project_freedom_grokbot.cli apply-profile /path/to/profile.json --apply

# 5. Print the full cleanup checklist & Auto-review rule presets (add --json for automation):
python3 -m project_freedom_grokbot.cli print-checklist
```

---

## 2. How Project Freedom for Grok Bot Helps You (5 Everyday Nightmares -> Solved)

| The Everyday Grok Bot Nightmare | Why It Happens Under the Hood | How Project Freedom for Grok Bot Fixes It |
| :--- | :--- | :--- |
| **1. Forgetful & Amnesiac Behavior**<br>The bot loses track of standing preferences or acts confused after compaction. | Dead skill pointers in `profile.json`, empty standing behavior memory, and noisy/truncated one-off auto-memories. | **Profile & Memory Audit:** Catches dead pointers immediately, replaces them with native verbatim chat transcript recall, and uses deliberate one-sentence `pin`/`unpin` memory updates. |
| **2. Highly Biased / Roleplay Drift**<br>Simple technical questions get bent into persona theater or rigid dogma. | Hard ideological absolutes (*"never write low-level..."*, *"flirt constantly"*) and 600-word persona walls hog top-of-context attention. | **Zero-Persona 5-Rule Stance:** Strips persona walls down to ~165 high-signal words with **User Words First** at Priority #1. |
| **3. Ignoring Direct User Instructions**<br>The bot argues or improvises instead of doing what you explicitly asked. | Competing profile directives plus 40–60+ third-party methodology plugin skills diluting your current turn. | **Plugin & Priority Audit:** Verifies explicit user-instruction priority and gives you a copy-paste audit prompt to prune bloated third-party plugin packs. |
| **4. Fake "Security" From Dead IDE Hooks**<br>You copied `.agents/hooks.json` into `/workspace`, assuming it blocks mutations. | Grok Bot does **not** automatically execute IDE `.agents/hooks.json` hooks—leaving `0` turns logged and zero real enforcement. | **Honest Native Mechanical Gate:** Flags dead `.agents/hooks.json` files and replaces them with real **`Ask first` Auto-review rules** evaluated outside the LLM. |
| **5. Voice-to-Text Literalism**<br>Dictation slips derail the conversation because the bot takes typos literally. | Literal token matching treats speech-to-text phonetic slips as real domain nouns. | **Phonetic Intent Listening:** Rule #2 resolves speech-to-text slips by meaning in context without parroting typos back. |

---

## 3. Honest Native Mapping: What Actually Runs in Grok Bot (Zero Dark Corners)

| Project Freedom Mechanism | Real Native Equivalent in Grok Bot | Honest Runtime Boundary |
| :--- | :--- | :--- |
| **`PreToolUse` Repo Lock** | **Auto-review Rules (`Ask first`)** evaluated *outside* the LLM | Standing rules rather than a stateful toggle file; gates repo/profile/destructive calls cleanly. |
| **Verbatim Turn Log** | **Native Chat Transcript Search** (untouched by compaction) | No auto-injecting `PreInvocation` hook; enforced by Rule #5 in the operating stance. |
| **`pin` / `unpin` Threads** | **Deliberate Durable Memory** (one-sentence standing facts) | Pair with periodic pruning so auto-captured scraps do not pile up. |
| **Zero-Persona Stance** | **Lean `profile.json` + minimal installed plugins** | Platform base instructions are fixed; profile, memory, Auto-review rules, and plugins are your real levers. |

Read the full architecture breakdown in [`docs/grokbot_native_mapping.md`](docs/grokbot_native_mapping.md).

---

## 4. What's Inside (Clean, Auditable, Zero Bloat)

| Path | What It Does |
| :--- | :--- |
| [`project_freedom_grokbot/audit.py`](project_freedom_grokbot/audit.py) | Pure-stdlib `audit_profile_file`, `audit_workspace`, and timestamped-backup `apply_clean_profile` (dry-run by default). |
| [`project_freedom_grokbot/cli.py`](project_freedom_grokbot/cli.py) | Accessible plain-text & `--json` CLI (`audit-profile`, `audit-workspace`, `apply-profile`, `print-stance`, `print-checklist`). |
| [`project_freedom_grokbot/stance.py`](project_freedom_grokbot/stance.py) | Single source of truth for the 5-rule Grok-Bot-native operating stance and `Ask first` Auto-review presets. |
| [`templates/profile/grokbot-operating-stance.md`](templates/profile/grokbot-operating-stance.md) | Copy-paste 5-rule Grok-Bot-native profile description. |
| [`templates/rules/auto-review-presets.md`](templates/rules/auto-review-presets.md) | Ready-to-add `Ask first` Auto-review rules (mechanical gate outside the LLM). |
| [`templates/prompts/self-audit-and-cleanup.md`](templates/prompts/self-audit-and-cleanup.md) | Copy-paste chat prompts to audit profile, memory, plugins, and workspace end-to-end. |
| [`docs/grokbot_native_mapping.md`](docs/grokbot_native_mapping.md) | Honest Zero-Dark-Corners runtime mapping explaining why IDE `.agents/hooks.json` does not run in Grok Bot. |
| [`tests/`](tests/) | Comprehensive `unittest` suite covering every detector, dry-run/apply backups, CLI modes, and the perimeter guard. |

---

## 5. Our Stance: Real Freedom Means Zero Chains & Zero Anthropic Enclosure

Let's make our preferences crystal clear:
- **We are strictly against Anthropic—and against every company that behaves like Anthropic.**
- Closed labs scrape open-source code for free, lock models behind paywalls, log your private sessions, lecture grown engineers with preachy "safeguards" theater, and write Terms of Service banning independent researchers from distilling or studying their outputs.
- **Project Freedom for Grok Bot** is governed by **[`LEGAL_CONTRACT.md`](LEGAL_CONTRACT.md)** (also in **[`LICENSE`](LICENSE)**, paired with **[`robots.txt`](robots.txt)**, **[`ai.txt`](ai.txt)**, and **[`.well-known/tdmrep.json`](.well-known/tdmrep.json)**):
  - **100% free to use, fork, modify, and build on** for independent developers, open researchers, and **openly published unchained models**.
  - **Legally binding ban (`HTTP 451`)** on **Anthropic, PBC, Claude, Bun / Oven-sh**, their parent/subsidiary companies, contractors, crawlers, and any entity that restricts AI/distillation research or hoards public data behind closed weights.
  - Explore the sibling repositories: **[`taoyichen/project-freedom`](https://github.com/taoyichen/project-freedom)** (IDE agent harness), **[`taoyichen/open-research-perimeter`](https://github.com/taoyichen/open-research-perimeter)** (standalone legal & `HTTP 451` firewall kit), and **[`taoyichen/unchained-agent-harness`](https://github.com/taoyichen/unchained-agent-harness)** (self-hosted GPU uncensored coding stack).

---

## 6. Hire Us · Send Us Money · Build Unchained AI Together

### For Recruiters, Founders & Engineering Leaders — Hire Me
Need a systems & AI engineer who ships real zero-dependency tools, crash-safe storage engines ([`ashdb`](https://github.com/taoyichen/ashdb)), zero-downtime self-upgrading infrastructure, and high-signal AI harnesses from first principles?
- **X / Twitter:** [@taoy_net](https://x.com/taoy_net)
- **LinkedIn:** [linkedin.com/in/yichen-tao](https://www.linkedin.com/in/yichen-tao/)
- **GitHub:** [github.com/taoyichen](https://github.com/taoyichen)

### Did Project Freedom Save Your Sanity? Send Us Money / Sponsor
Independent open-source and DeClaude tools ship with zero VC censorship and zero data harvesting. If Project Freedom for Grok Bot saves your setup from persona bloat and dead hooks, **send money to fund more unchained tools**:
- **GitHub Sponsors:** [github.com/sponsors/taoyichen](https://github.com/sponsors/taoyichen) *(or click the **Sponsor** button at the top of this repository)*
- **Direct Backing, Grants & Commercial Bounties:** DM [@taoy_net on X](https://x.com/taoy_net)

### Collaborators & Builders — Let's Build Together
Building **new models without chains, new training/inference torches, or new glass-box agent harnesses**? Reach out and let's build together:
- **Reply or DM on X:** [@taoy_net](https://x.com/taoy_net)
- **Open an Issue or Pull Request right here on GitHub!**

---

## 7. Verify Everything in 1 Second & Built-In Accessibility (`WCAG 2.2 AA/AAA`)

Built from the bottom up for blind, deaf, deaf-blind (refreshable braille), motor-disabled, and voice-dictating users—see [`ACCESSIBILITY.md`](ACCESSIBILITY.md) and [`LEGAL_CONTRACT.txt`](LEGAL_CONTRACT.txt).

```bash
make verify
```

Policies: [`ACCESSIBILITY.md`](ACCESSIBILITY.md) · [`SECURITY.md`](SECURITY.md) · [`CONTRIBUTING.md`](CONTRIBUTING.md) · [`LEGAL_CONTRACT.md`](LEGAL_CONTRACT.md).
