"""LLM eval harness: run a fixed case set after every prompt or model
change, score each answer, and keep failures visible instead of vibes.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class EvalCase:
    id: str
    prompt: str
    expected_keywords: list[str]
    category: str = "general"


@dataclass(frozen=True)
class EvalResult:
    case: EvalCase
    output: str
    passed: bool
    missing: list[str]


@dataclass(frozen=True)
class EvalReport:
    total: int
    passed: int
    pass_rate: float
    results: list[EvalResult]

    @property
    def failures(self) -> list[EvalResult]:
        return [result for result in self.results if not result.passed]


def keyword_judge(case: EvalCase, output: str) -> tuple[bool, list[str]]:
    lowered = output.lower()
    missing = [word for word in case.expected_keywords if word.lower() not in lowered]
    return not missing, missing


class EvalHarness:
    def __init__(
        self,
        system: Callable[[str], str],
        cases: list[EvalCase],
        judge: Callable[[EvalCase, str], tuple[bool, list[str]]] | None = None,
    ):
        self.system = system
        self.cases = cases
        self.judge = judge or keyword_judge

    def run(self) -> EvalReport:
        results: list[EvalResult] = []
        for case in self.cases:
            try:
                output = self.system(case.prompt)
            except Exception as exc:
                output = f"ERROR: {exc}"
            passed, missing = self.judge(case, output)
            results.append(EvalResult(case, output, passed, missing))
        passed_count = sum(1 for result in results if result.passed)
        total = len(results)
        return EvalReport(
            total=total,
            passed=passed_count,
            pass_rate=round(passed_count / total, 4) if total else 0.0,
            results=results,
        )


def sample_cases() -> list[EvalCase]:
    topics = [
        ("rag", "hybrid retrieval", ["keyword", "vector", "citations"]),
        ("gateway", "an LLM gateway", ["routing", "cache", "cost"]),
        ("agent", "agent guardrails", ["validate", "destructive", "tools"]),
        ("sql", "text to SQL safety", ["select", "read only", "query"]),
        ("evals", "LLM evals", ["cases", "score", "regression"]),
    ]
    templates = [
        "Explain {topic} for a backend engineer.",
        "What problem does {topic} solve?",
        "How would you test {topic}?",
        "What can go wrong with {topic}?",
        "Give a production checklist for {topic}.",
        "Why does {topic} matter on a resume?",
    ]
    cases: list[EvalCase] = []
    number = 1
    for category, topic, keywords in topics:
        for template in templates:
            cases.append(
                EvalCase(
                    id=f"case-{number:02d}",
                    prompt=template.format(topic=topic),
                    expected_keywords=keywords,
                    category=category,
                )
            )
            number += 1
    return cases
