# Grounded-or-Not Checker

A small deterministic tool that checks answer claims against a reference text.
It reports a verdict and the reference sentence used as evidence for each claim.

## Run it

```console
python -m grounded --reference examples/policy.txt --answer examples/answer_mixed.txt
```

Add `--json` to print the same results as JSON. Run the tests with either command:

```console
py -m unittest -v
python -m unittest -v
```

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
- The thresholds are simple fixed rules and have not been tuned beyond a small
  set of examples.

## What I’d change

Replace word overlap with sentence embeddings or a small local natural language
inference model that distinguishes entailment, contradiction, and neutral
statements. Keep the number check as a hard rule on top.

## How I used Codex

<!-- TODO: Fill in what Codex proposed, what I pushed back on, and why. -->
