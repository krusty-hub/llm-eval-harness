import unittest

from llm_eval_harness import EvalCase, EvalHarness, sample_cases


class EvalTests(unittest.TestCase):
    def test_harness_scores_cases(self):
        harness = EvalHarness(
            system=lambda prompt: "Caching reduces cost and latency.",
            cases=[
                EvalCase("1", "Why cache?", ["caching", "cost"]),
                EvalCase("2", "Why cache?", ["security"]),
            ],
        )
        report = harness.run()
        self.assertEqual(report.total, 2)
        self.assertEqual(report.passed, 1)
        self.assertEqual(report.pass_rate, 0.5)
        self.assertEqual(report.failures[0].missing, ["security"])

    def test_sample_set_has_30_cases(self):
        cases = sample_cases()
        self.assertEqual(len(cases), 30)
        self.assertEqual(len({case.id for case in cases}), 30)

    def test_system_error_counts_as_failure(self):
        def broken(prompt):
            raise RuntimeError("model down")

        report = EvalHarness(broken, [EvalCase("1", "Hi", ["hello"])]).run()
        self.assertEqual(report.passed, 0)
        self.assertIn("ERROR", report.results[0].output)


if __name__ == "__main__":
    unittest.main()
