"""Tests for the deterministic grounding checker."""

from pathlib import Path
import unittest

from grounded.checker import check


ROOT = Path(__file__).resolve().parents[1]


def read_example(name: str) -> str:
    """Read one text example from the repository."""
    return (ROOT / "examples" / name).read_text(encoding="utf-8")


class CheckerTests(unittest.TestCase):
    """Exercise the planned example cases and known limitation."""

    def test_supported_example(self) -> None:
        results = check(read_example("policy.txt"), read_example("answer_supported.txt"))
        self.assertTrue(results)
        self.assertTrue(all(result.verdict == "supported" for result in results))

    def test_unsupported_example(self) -> None:
        results = check(read_example("policy.txt"), read_example("answer_unsupported.txt"))
        self.assertEqual(["unsupported", "unsupported"], [r.verdict for r in results])
        self.assertIn("90", results[1].reason)

    def test_mixed_example(self) -> None:
        results = check(read_example("policy.txt"), read_example("answer_mixed.txt"))
        verdicts = [result.verdict for result in results]
        self.assertEqual("supported", verdicts[0])
        self.assertEqual("contradicted", verdicts[1])
        self.assertIn(verdicts[2], {"supported", "partial"})

    def test_unmatched_number_is_unsupported(self) -> None:
        result = check(read_example("policy.txt"), "Refund within 60 days.")[0]
        self.assertEqual("unsupported", result.verdict)
        self.assertIn("60", result.reason)

    @unittest.expectedFailure
    def test_synonym_and_paraphrase_limitation(self) -> None:
        # Word overlap cannot connect "money back" or "a month" to policy terms.
        result = check(read_example("policy.txt"), "You can get your money back within a month.")[0]
        self.assertEqual("supported", result.verdict)


if __name__ == "__main__":
    unittest.main()
