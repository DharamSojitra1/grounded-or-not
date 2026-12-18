# Instructions for Codex

- Read PLAN.md before writing any code. Follow its build order.
- Before you start, review PLAN.md critically: list anything that is unclear,
  risky, or over-engineered, and suggest changes. Wait for my approval.
- Python standard library only. Do not add dependencies or call any API or LLM.
- Keep functions small, with type hints and short docstrings.
- After each step, run `python -m unittest -v` and show the result.
- Do not change the expected verdicts in tests just to make them pass. If a test
  fails, explain why and ask me first.
- Commit after each step with a clear message.
