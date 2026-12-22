
"""
Twiggy Genie - Evaluation Report Generator.

Combines:
1. Deterministic Python evaluations.
2. Groq LLM evaluations.

Generates a timestamped JSON report.
"""

import asyncio
import json

from datetime import datetime, timezone
from pathlib import Path

from .eval_runner import run_evaluations
from .llm_eval import run_llm_evaluations, LLM_TEST_CASES
from .eval_cases import TEST_CASES


# Reports are saved inside genie/evaluation_reports/
REPORT_DIR = Path(__file__).resolve().parent / "evaluation_reports"


def calculate_score(passed, total):
    if total == 0:
        return 0.0

    return round((passed / total) * 100, 2)


def build_category_scores(llm_results):
    """Calculate scores for individual LLM evaluation categories."""

    categories = {}

    for result in llm_results:
        test_id = result["id"]

        test_case = next(
            (
                case for case in LLM_TEST_CASES
                if case["id"] == test_id
            ),
            None,
        )

        category = (
            test_case.get("category", "llm_behavior")
            if test_case else "llm_behavior"
        )

        if category not in categories:
            categories[category] = {
                "total": 0,
                "passed": 0,
                "failed": 0,
            }

        categories[category]["total"] += 1

        if result["passed"]:
            categories[category]["passed"] += 1
        else:
            categories[category]["failed"] += 1

    for category, stats in categories.items():
        stats["score"] = calculate_score(
            stats["passed"],
            stats["total"],
        )

    return categories


def build_report(deterministic, llm):
    """Combine both evaluation results into one report."""

    deterministic_total = deterministic["total"]
    deterministic_passed = deterministic["passed"]

    llm_total = llm["total"]
    llm_passed = llm["passed"]

    total = deterministic_total + llm_total
    passed = deterministic_passed + llm_passed
    failed = total - passed

    return {
        "project": "Twiggy Genie",
        "report_type": "Evaluation Report",
        "generated_at": datetime.now(timezone.utc).isoformat(),

        "dataset": {
            "scenarios": len(TEST_CASES),
            "description": "Evaluation scenario definitions",
        },

        "summary": {
            "total_tests": total,
            "passed": passed,
            "failed": failed,
            "score": calculate_score(passed, total),
            "status": "PASS" if failed == 0 else "FAIL",
        },

        "deterministic_evaluation": {
            "total": deterministic_total,
            "passed": deterministic_passed,
            "failed": deterministic["failed"],
            "score": deterministic["score"],
            "failures": [
                {
                    "test": name,
                    "reason": reason,
                }
                for name, reason in deterministic["failures"]
            ],
        },

        "llm_evaluation": {
            "total": llm_total,
            "passed": llm_passed,
            "failed": llm["failed"],
            "score": llm["score"],
            "category_scores": build_category_scores(
                llm["results"]
            ),
            "results": llm["results"],
        },
    }


def save_report(report):
    """Save the report as a timestamped JSON file."""

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S"
    )

    filename = f"evaluation_{timestamp}.json"
    filepath = REPORT_DIR / filename

    with filepath.open("w", encoding="utf-8") as file:
        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False,
        )

    return filepath


async def run_full_evaluation():
    """Run both evaluations and generate the combined report."""

    print("\nStarting Twiggy Genie full evaluation...")

    # Run deterministic tests.
    print("\nRunning deterministic evaluations...")
    deterministic = run_evaluations()

    # Run actual LLM tests.
    print("\nRunning Groq LLM evaluations...")
    llm = await run_llm_evaluations()

    # Combine results.
    report = build_report(deterministic, llm)

    # Save report.
    filepath = save_report(report)

    # Display final summary.
    summary = report["summary"]

    print("\n" + "=" * 55)
    print("       TWIGGY GENIE FINAL EVALUATION REPORT")
    print("=" * 55)

    print("Total tests:", summary["total_tests"])
    print("Passed:", summary["passed"])
    print("Failed:", summary["failed"])
    print("Overall score:", f"{summary['score']}%")
    print("Status:", summary["status"])

    print("-" * 55)

    print("Deterministic score:",
          f"{deterministic['score']}%")

    print("LLM score:",
          f"{llm['score']}%")

    print("-" * 55)

    print("Report saved at:")
    print(filepath)

    print("=" * 55)

    return report


def main():
    return asyncio.run(run_full_evaluation())


if __name__ == "__main__":
    main()
