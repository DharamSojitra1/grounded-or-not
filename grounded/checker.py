"""Compare answer claims with sentences from a reference document."""

from dataclasses import dataclass
import re

OVERLAP_UNSUPPORTED = 0.3
OVERLAP_SUPPORTED = 0.6
OVERLAP_CONTRADICTION = 0.5

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "being", "but",
    "by", "can", "for", "from", "get", "in", "into", "is", "it", "of",
    "on", "or", "our", "the", "their", "this", "to", "we", "will",
    "within", "with", "you", "your",
}
NEGATIONS = {"not", "no", "never", "cannot", "non"}
NUMBER_WORDS = {
    "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
    "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10",
    "thirty": "30", "sixty": "60", "ninety": "90",
}
FACT_RE = re.compile(
    r"\b(?:\d+(?:\.\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|"
    r"thirty|sixty|ninety)\s*(?:-?\s*(?:day|days|hour|hours|business|%|percent|dollar|dollars))?\b|"
    r"\$\s*\d+(?:\.\d+)?",
    re.IGNORECASE,
)
SENTENCE_RE = re.compile(r"(?<=[.!?])(?:\s+|$)")


@dataclass
class ClaimResult:
    """Verdict and evidence for one answer claim."""

    claim: str
    verdict: str
    score: float
    evidence: str | None
    reason: str


def _sentences(text: str) -> list[str]:
    """Split text at sentence-ending punctuation."""
    return [part.strip() for part in SENTENCE_RE.split(text.strip()) if part.strip()]


def _claims(answer: str) -> list[str]:
    """Split answer sentences at sentence ends and semicolons."""
    result: list[str] = []
    for sentence in _sentences(answer):
        result.extend(part.strip() for part in sentence.split(";") if part.strip())
    return result


def _tokens(text: str) -> set[str]:
    """Normalize text to a set of non-stopword content tokens."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    normalized: set[str] = set()
    for word in words:
        if word in STOPWORDS:
            continue
        if word.endswith("ing") and len(word) > 4:
            word = word[:-3]
        elif word.endswith("ed") and len(word) > 3:
            word = word[:-2]
        elif word.endswith("s") and len(word) > 3:
            word = word[:-1]
        if word and word not in STOPWORDS:
            normalized.add(word)
    return normalized


def _negations(text: str) -> set[str]:
    """Return negation markers, retaining contraction tokens."""
    raw = set(re.findall(r"[a-z0-9]+", text.lower()))
    result = raw & NEGATIONS
    if re.search(r"\bcan['’]t\b", text.lower()):
        result.add("can't")
    if re.search(r"\bwon['’]t\b", text.lower()):
        result.add("won't")
    return result


def _facts(text: str) -> set[str]:
    """Extract numeric facts and normalize supported number words."""
    facts: set[str] = set()
    for match in FACT_RE.finditer(text.lower()):
        fact = re.sub(r"\s+", " ", match.group(0)).strip().replace("-", " ")
        fact = re.sub(r"\s+", " ", fact)
        for word, digit in NUMBER_WORDS.items():
            fact = re.sub(rf"\b{word}\b", digit, fact)
        facts.add(fact)
    return facts


def check(reference: str, answer: str) -> list[ClaimResult]:
    """Return a deterministic verdict for each claim in the answer."""
    reference_sentences = _sentences(reference)
    reference_tokens = [_tokens(sentence) for sentence in reference_sentences]
    results: list[ClaimResult] = []
    for claim in _claims(answer):
        claim_tokens = _tokens(claim)
        if not claim_tokens:
            continue
        best_index = -1
        best_score = -1.0
        for index, sentence_tokens in enumerate(reference_tokens):
            score = len(claim_tokens & sentence_tokens) / len(claim_tokens)
            if score > best_score:
                best_index, best_score = index, score
        evidence = reference_sentences[best_index] if best_index >= 0 else None
        score = max(best_score, 0.0)
        claim_facts = _facts(claim)
        evidence_facts = _facts(evidence or "")
        missing_facts = claim_facts - evidence_facts
        claim_neg = _negations(claim)
        evidence_neg = _negations(evidence or "")
        negation_mismatch = bool(claim_neg) != bool(evidence_neg)

        if score >= OVERLAP_CONTRADICTION and negation_mismatch:
            verdict = "contradicted"
            reason = f"negation mismatch with: {evidence}"
        elif missing_facts:
            verdict = "unsupported"
            reason = f"{sorted(missing_facts)[0]!r} not found in matched evidence"
        elif score < OVERLAP_UNSUPPORTED:
            verdict = "unsupported"
            reason = f"overlap {score:.2f} below {OVERLAP_UNSUPPORTED:.1f}"
        elif score >= OVERLAP_SUPPORTED:
            verdict = "supported"
            reason = f"overlap {score:.2f}"
        else:
            verdict = "partial"
            reason = f"overlap {score:.2f}"
        results.append(ClaimResult(claim, verdict, score, evidence, reason))
    return results
