# LLM Eval Harness

[![Tests](https://github.com/krusty-hub/llm-eval-harness/actions/workflows/tests.yml/badge.svg)](https://github.com/krusty-hub/llm-eval-harness/actions/workflows/tests.yml)

I built an eval harness that runs a fixed set of cases against an LLM system after every prompt or model change, scores each answer, and reports failures with the exact expectations that were missed.

Prompt changes feel like improvements until they quietly break old behavior. A fixed case set turns that feeling into a number.

## Features

- Thirty sample cases across retrieval, gateways, guardrails, text to SQL, and evals.
- Keyword based judging by default, with a custom judge interface for stricter scoring.
- Pass rate reporting that can gate a release in CI.
- Failure details that keep the case, output, and missing expectations together.
- System under test is any callable that takes a prompt and returns text.

## Run it

```bash
python3 demo.py
python3 -m unittest discover -s tests -v
```

No third party packages are required.

## Example

```python
from llm_eval_harness import EvalHarness, sample_cases

def system(prompt: str) -> str:
    return "Use keyword search plus vector search, rerank, and cite sources."

report = EvalHarness(system, sample_cases()).run()
print(report.passed, report.total, report.pass_rate)
for failure in report.failures:
    print(failure.case.id, failure.missing)
```

## Production upgrade path

- Human reviewed golden answers for high value cases.
- An LLM judge calibrated against human scores.
- Latency and cost thresholds beside quality scores.
- Case sets versioned with the prompt they test.
- CI reports that block merges when pass rate drops.

## Why this matters

Testing an LLM system like code means fixed inputs, expected behavior, and a score that can regress. Without that, every prompt edit is a guess.
