# Plan: Grounded-or-Not Checker

## Goal
A small tool that takes a **reference document** (e.g. a support policy) and an
**AI answer**, splits the answer into claims, and gives each claim a verdict:
is it supported by the reference or not? Deterministic only: no paid APIs, no LLM calls.

## Constraints
- Python 3.10+, **standard library only** (no pip install needed).
- Runs with one command:
  - CLI: `python -m grounded --reference examples/policy.txt --answer examples/answer_mixed.txt`
  - Tests: `python -m unittest -v`
- Output must be easy to read and must show *evidence* for every verdict.
- Keep the code small and readable (~150–250 lines for the core).

## Repo layout
```
grounded/
  __init__.py
  __main__.py        # CLI entry (argparse), prints a table, --json flag for JSON
  checker.py         # core logic
examples/
  policy.txt         # reference document
  answer_supported.txt
  answer_unsupported.txt
  answer_mixed.txt
tests/
  test_checker.py
README.md
AGENTS.md
PLAN.md
```

## Core API
```python
check(reference: str, answer: str) -> list[ClaimResult]

@dataclass
class ClaimResult:
    claim: str
    verdict: str          # "supported" | "partial" | "unsupported" | "contradicted"
    score: float          # 0.0–1.0 overlap score
    evidence: str | None  # best-matching reference sentence
    reason: str           # short human-readable explanation
```

## Algorithm (in checker.py)
1. **Split into sentences.** Regex split on `. ! ?` followed by a space or the end of the text.
   Apply this to both the reference and the answer.
2. **Split answer sentences into claims.** Further split on `;` and on `, and ` / ` and `
   when both sides are long enough to be a claim (>= 3 content words).
3. **Normalize.** Lowercase, strip punctuation, drop a small built-in stopword list,
   light stemming (strip trailing `s`, `ed`, `ing`) so "refunds" matches "refund".
4. **Extract hard facts** from each claim with regex:
   - numbers and numbers with units: `30 days`, `$50`, `14-day`, `48 hours`, `10%`
   Normalize number words "one"–"ten" and "thirty", "sixty", "ninety" to digits.
5. **Find the best evidence.** For each claim, compare it with every reference sentence and
   keep the one with the highest content-word overlap
   (overlap = |claim ∩ ref| / |claim content words|).
6. **Decide the verdict, in this order:**
   - **contradicted**: the best evidence sentence has overlap >= 0.5 AND one side has a
     negation (`not, no, never, cannot, can't, won't, non-`, "non-refundable") that the
     other side lacks.
   - **unsupported**: the claim has a hard fact (number/amount) that appears nowhere
     in the reference, OR overlap < 0.3.
   - **supported**: overlap >= 0.6 and every hard fact in the claim is in the reference.
   - **partial**: everything else.
   - Put the thresholds in named constants at the top of the file.
7. **Reason string.** Say why, e.g. `"'90 days' not found in reference"`,
   `"negation mismatch with: Digital goods are non-refundable."`, `"overlap 0.82"`.

## Stretch (only if core is done and tests pass)
- **Missing required facts:** optional `--required` file with one fact per line;
  report each required fact that no claim covers.
- **Off-topic:** if *all* claims have overlap < 0.15, add a summary flag `off_topic: true`.

## Example reference (examples/policy.txt)
```
Customers can request a refund within 30 days of purchase.
A receipt or order number is required for all refunds.
Digital goods are non-refundable.
Shipping fees are not refunded.
Refunds are issued to the original payment method within 5 business days.
```

## Example answers
- **answer_supported.txt**: "You can request a refund within 30 days of purchase. You will need your receipt or order number."
- **answer_unsupported.txt**: "We offer free return shipping on every order. Refunds are available for up to 90 days."
- **answer_mixed.txt**: "You can get a refund within 30 days of purchase. Digital goods can also be refunded. Refunds usually arrive within 5 business days."
  - expected: claim 1 supported, claim 2 contradicted, claim 3 supported or partial.

## Tests (tests/test_checker.py, unittest)
1. Supported case: every claim is `supported`.
2. Unsupported case: every claim is `unsupported`; the 90-day claim's reason mentions `90`.
3. Mixed case: at least one supported and one contradicted or unsupported.
4. Number check: "refund within 60 days" against the policy gives `unsupported`.
5. **Known failure (documented, not hidden):** "You can get your money back within a month"
   should be supported but the checker won't say so. Use `@unittest.expectedFailure`
   and explain why in a comment.

## README.md must contain
- What it does (2–3 lines)
- How to run (CLI command and test command), with sample output pasted in
- How it works (the verdict rules, short)
- **Where it gets it wrong:** paraphrase/synonyms ("money back" vs "refund",
  "a month" vs "30 days"), implied facts, sentence-splitting edge cases,
  threshold tuning done on only a few examples
- **What I'd change:** replace word overlap with sentence embeddings or a small
  local NLI model (entailment / contradiction / neutral), keep the number check
  as a hard rule on top
- **How I used Codex:** what it proposed, what I pushed back on, and why
  (fill this in yourself)

## Build order
1. checker.py with check() and the dataclass
2. examples/ files
3. tests: get them green
4. CLI (__main__.py)
5. README with real output pasted in
6. Stretch goals only if time is left
