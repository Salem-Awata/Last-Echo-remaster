# Last Echo agent rules
- pygame-ce isometric game. Art pipeline: tools/art/, assets/steel_archive/, flag LAST_ECHO_ART=steel. Read docs/ART_BIBLE.md before any art or renderer work.
- Never run: git reset --hard, git checkout ., git clean, git push --force, git branch -D. Never switch branches or commit unless I ask.
- Do not change gameplay (rules, collision, AI, damage, balance, timing). Draw hooks stay behind the flag, and flag OFF must stay pixel-identical.
- Do not delete old art or tests. Do not edit tests to make them pass; the 9 known failures are in tests/baseline_failures.txt.
- Work in small steps: state the plan, make one change, run the check, report the real output. Never claim something passed without running it. If you cannot run it, write NOT VERIFIED.
- Windows + PowerShell. Use the project's .venv.
