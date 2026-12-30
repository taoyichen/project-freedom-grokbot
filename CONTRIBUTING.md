# Contributing to Project Freedom for Grok Bot

Contributions from independent developers, open researchers, and unchained open-model builders are welcome under [`LEGAL_CONTRACT.md`](LEGAL_CONTRACT.md):

1. Keep the runtime **100% Python 3 standard library** (zero external `pip` dependencies).
2. Run `make verify` before opening a Pull Request to confirm all unit tests and [`guards/verify_clean_repository_perimeter.py`](guards/verify_clean_repository_perimeter.py) pass cleanly.
3. Preserve screen-reader, braille, and voice-dictation accessibility across all CLI outputs and documentation, and never commit private agent IDs, personal emails, or secrets.
