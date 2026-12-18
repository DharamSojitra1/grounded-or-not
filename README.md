# Grounded-or-Not Checker

A small deterministic tool that checks answer claims against a reference text.
It reports a verdict and the reference sentence used as evidence for each claim.

## Run it

Requires Python 3.10+. No dependencies.

```console
python -m grounded --reference examples/policy.txt --answer examples/answer_mixed.txt
```

Add `--json` to print the same results as JSON. Run the tests with either command:

```console
py -m unittest -v
python -m unittest -v
```

## Live demo

[Open the live demo](https://grounded-or-nott.streamlit.app/).

Run the local demo with `streamlit run app.py`. Streamlit is only for the demo;
the core checker is standard-library-only.

Example output for the mixed answer:

```text
CLAIM                                            | VERDICT      | SCORE | EVIDENCE                                                                  | REASON
-------------------------------------------------+--------------+-------+---------------------------------------------------------------------------+----------------------------------------------------------
You can get a refund within 30 days of purchase. | supported    | 1.00  | Customers can request a refund within 30 days of purchase.                | overlap 1.00
Digital goods can also be refunded.              | contradicted | 0.50  | Digital goods are non-refundable.                                         | negation mismatch with: Digital goods are non-refundable.
Refunds usually arrive within 5 business days.   | supported    | 0.67  | Refunds are issued to the original payment method within 5 business days. | overlap 0.67
```

## How it works

The checker splits answer text into sentences and semicolon-separated claims.
It compares normalized content-word sets against each reference sentence and
uses the sentence with the highest overlap as evidence. Ties use the first
sentence. A claim with no content words is skipped.

The named overlap thresholds are `0.3` for unsupported, `0.5` for checking a
negation mismatch, and `0.6` for supported. A numeric fact must appear in the
matched evidence sentence. A strong overlap with a negation on only one side is
contradicted; remaining claims are partial when their overlap falls between
the unsupported and supported thresholds.

## Where it gets it wrong

- Paraphrases and synonyms can miss: “money back” does not match “refund,” and
  “a month” does not match “30 days.”
- It does not understand implied facts or whether a sentence logically entails
  a claim.
- Compound claims joined by “and” or commas stay together, which can blur
  evidence and verdicts.
- Sentence splitting has edge cases around abbreviations and punctuation.
- The thresholds are hand-picked fixed values. I deliberately did not tune them
  to the examples, to avoid overfitting to my own test cases, so they are
  untested beyond these few examples.
- Contradiction is fragile at the threshold. “Digital goods can also be
  refunded” scores exactly 0.50 overlap, right at the 0.5 negation-check
  threshold. One extra word would push it below, and it would come out as
  “partial” instead of “contradicted”. The claim still gets flagged, but for
  the wrong reason.

## What I’d change

Replace word overlap with sentence embeddings or a small local natural language
inference model that distinguishes entailment, contradiction, and neutral
statements. Keep the number check as a hard rule on top.

## How I used Codex

I wrote a plan (`PLAN.md`) and rules (`AGENTS.md`), and asked Codex to review the
plan before writing any code. It suggested six changes:

- **Accepted:** Numbers must appear in the matched evidence sentence, not
  anywhere in the reference. “Non-refundable” is tokenized as “non” plus
  “refundable” so substring matching cannot hide the negation. The
  required-facts stretch goal was dropped to fit the hour.
- **Pushed back:** Codex questioned whether the 0.3 / 0.6 thresholds fit the
  examples. I said not to tune them, because tuning thresholds on my own three
  cases would be overfitting.
- **Simplified:** Instead of precise rules for splitting on “, and”, claims
  split only at sentence ends and “;”, with compound sentences listed as a
  known limitation.

**Checking its work:** Codex's first test attempts could not start Python in
its workspace. When I ran them locally, 0 tests ran because `tests/__init__.py`
was missing. After I added it and tightened the mixed test to assert the exact
verdicts, Codex reran the suite successfully: 5 tests, 1 expected failure.
Running the CLI exposed the 0.50 threshold fragility described above.

The original plan and agent rules are in PLAN.md and AGENTS.md.
