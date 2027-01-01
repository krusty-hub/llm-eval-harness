from llm_eval_harness import EvalHarness, sample_cases


def demo_system(prompt: str) -> str:
    """Small rule based system under test for the local demo."""
    lowered = prompt.lower()
    if "hybrid retrieval" in lowered:
        return "Use keyword search plus vector search, rerank results, and answer with citations."
    if "llm gateway" in lowered:
        return "Use routing by complexity, a response cache, provider fallback, and cost tracking."
    if "agent guardrails" in lowered:
        return "Validate tool inputs and outputs, and block destructive tools before execution."
    if "text to sql" in lowered:
        return "Allow select only, use a read only role, and show the query with the answer."
    if "llm evals" in lowered:
        return "Keep fixed cases, score every run, and treat failures as regressions."
    return "No answer."


def main() -> None:
    report = EvalHarness(demo_system, sample_cases()).run()
    print(f"Cases: {report.total}")
    print(f"Passed: {report.passed}")
    print(f"Pass rate: {report.pass_rate:.0%}")
    for failure in report.failures:
        print(f"FAIL {failure.case.id}: missing {failure.missing}")


if __name__ == "__main__":
    main()
