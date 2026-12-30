# Security Policy

## Local-Only Zero-Exfiltration Design
- **Zero Network Calls & Zero Third-Party Dependencies:** `project-freedom-grokbot` uses **100% Python 3 standard library** (`argparse`, `dataclasses`, `datetime`, `json`, `pathlib`, `re`, `shutil`). It never makes network calls, never installs external packages, and never transmits your profile or workspace data anywhere.
- **Dry-Run By Default & Timestamped Backups:** `apply-profile` runs in non-destructive dry-run mode unless `--apply` is explicitly passed, and always writes a timestamped `.bak` backup before modifying any `profile.json`.
- **Mechanical Approval Outside the LLM:** Repository mutations, deletions, and external side effects are gated by Grok Bot's native `Ask first` Auto-review rules (`templates/rules/auto-review-presets.md`), which execute outside the language model.

## Reporting Vulnerabilities
Report security issues privately via X DM to [@taoy_net](https://x.com/taoy_net) or via GitHub Security Advisories on [`taoyichen/project-freedom-grokbot`](https://github.com/taoyichen/project-freedom-grokbot).
