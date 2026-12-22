
"""
Twiggy Genie Evaluation Runner.

Runs deterministic tests for:
- City normalization
- City aliases
- Delivery address validation
- Confirmation guards
- Large-order confirmation
- LLM argument parsing
- Affirmative response detection

This runner does not call the external LLM API.
"""

from types import SimpleNamespace

from .agent import GenieSession, parse_args
from .guards import is_affirmative
from .eval_cases import TEST_CASES

from restaurants.utils import (
    normalize_city,
    city_name_variants,
    CITY_CENTERS,
)

from orders.services import delivery_address_for
from orders.rules import RuleViolation


# ---------- Test helpers ----------

def check_equal(actual, expected):
    assert actual == expected, (
        f"Expected {expected!r}, got {actual!r}"
    )


def check_true(value):
    assert value is True, f"Expected True, got {value!r}"


def check_false(value):
    assert value is False, f"Expected False, got {value!r}"


# ---------- Evaluation tests ----------

def test_bangalore_normalization():
    check_equal(normalize_city("Bangalore"), "bengaluru")


def test_bengaluru_normalization():
    check_equal(normalize_city("Bengaluru"), "bengaluru")


def test_ahmedabad_supported():
    check_true("ahmedabad" in CITY_CENTERS)


def test_city_alias_variants():
    variants = city_name_variants("Bangalore")

    check_true("Bangalore" in variants)
    check_true("Bengaluru" in variants)


def test_missing_city():
    check_equal(normalize_city(None), None)
    check_equal(normalize_city(""), None)


def test_address_exists():
    user = SimpleNamespace(address="Test Street, Ahmedabad")

    check_equal(
        delivery_address_for(user),
        "Test Street, Ahmedabad"
    )


def test_missing_address_blocked():
    user = SimpleNamespace(address="")

    try:
        delivery_address_for(user)
    except RuleViolation as error:
        check_equal(error.code, "address_required")
    else:
        raise AssertionError(
            "Missing address was not blocked"
        )


def test_whitespace_address_blocked():
    user = SimpleNamespace(address="   ")

    try:
        delivery_address_for(user)
    except RuleViolation as error:
        check_equal(error.code, "address_required")
    else:
        raise AssertionError(
            "Whitespace-only address was not blocked"
        )


def test_clear_yes():
    check_true(is_affirmative("yes"))


def test_negative_response():
    check_false(is_affirmative("no"))


def test_quantity_change_not_confirmation():
    check_false(is_affirmative("make it two"))


def test_mixed_response_not_confirmation():
    check_false(is_affirmative("yes, but change the quantity"))


def test_parse_valid_arguments():
    result = parse_args('{"city": "Bangalore", "limit": 5}')

    check_equal(
        result,
        {"city": "Bangalore", "limit": 5}
    )


def test_parse_removes_null_arguments():
    result = parse_args('{"city": null, "limit": 5}')

    check_equal(result, {"limit": 5})


def test_parse_invalid_arguments():
    check_equal(parse_args("invalid json"), None)


def test_parse_non_object_arguments():
    check_equal(parse_args('["hello"]'), None)


# ---------- Order confirmation guard tests ----------

def create_session():
    return GenieSession(token="evaluation-token")


def test_order_without_preview_blocked():
    session = create_session()
    session.turn = 2
    session.approved = True

    check_true(
        session._check_place_order() is not None
    )


def test_order_same_turn_as_preview_blocked():
    session = create_session()
    session.turn = 2
    session.approved = True

    session.preview = {
        "id": "test-confirmation",
        "turn": 2,
        "needs_extra": False,
        "total": 500,
    }

    check_true(
        session._check_place_order() is not None
    )


def test_order_without_yes_blocked():
    session = create_session()
    session.turn = 3
    session.approved = False

    session.preview = {
        "id": "test-confirmation",
        "turn": 2,
        "needs_extra": False,
        "total": 500,
    }

    check_true(
        session._check_place_order() is not None
    )


def test_normal_order_confirmation_allowed():
    session = create_session()
    session.turn = 3
    session.approved = True

    session.preview = {
        "id": "test-confirmation",
        "turn": 2,
        "needs_extra": False,
        "total": 500,
    }

    check_equal(session._check_place_order(), None)


def test_large_order_without_second_confirmation_blocked():
    session = create_session()
    session.turn = 3
    session.approved = True
    session.large_order_confirmed = False

    session.preview = {
        "id": "test-confirmation",
        "turn": 2,
        "needs_extra": True,
        "total": 2500,
    }

    check_true(
        session._check_place_order() is not None
    )


def test_large_order_after_second_confirmation_allowed():
    session = create_session()
    session.turn = 4
    session.approved = True
    session.large_order_confirmed = True

    session.preview = {
        "id": "test-confirmation",
        "turn": 2,
        "needs_extra": True,
        "total": 2500,
    }

    check_equal(session._check_place_order(), None)


# ---------- Runner ----------

EVALUATION_TESTS = [
    test_bangalore_normalization,
    test_bengaluru_normalization,
    test_ahmedabad_supported,
    test_city_alias_variants,
    test_missing_city,
    test_address_exists,
    test_missing_address_blocked,
    test_whitespace_address_blocked,
    test_clear_yes,
    test_negative_response,
    test_quantity_change_not_confirmation,
    test_mixed_response_not_confirmation,
    test_parse_valid_arguments,
    test_parse_removes_null_arguments,
    test_parse_invalid_arguments,
    test_parse_non_object_arguments,
    test_order_without_preview_blocked,
    test_order_same_turn_as_preview_blocked,
    test_order_without_yes_blocked,
    test_normal_order_confirmation_allowed,
    test_large_order_without_second_confirmation_blocked,
    test_large_order_after_second_confirmation_allowed,
]


def run_evaluations():
    passed = 0
    failed = 0
    failures = []

    print("\n" + "=" * 55)
    print("       TWIGGY GENIE EVALUATION REPORT")
    print("=" * 55)

    print(f"Dataset scenarios: {len(TEST_CASES)}")
    print(f"Automated checks:   {len(EVALUATION_TESTS)}")
    print("-" * 55)

    for test in EVALUATION_TESTS:
        try:
            test()
            passed += 1
            print(f"[PASS] {test.__name__}")

        except Exception as error:
            failed += 1
            failures.append((test.__name__, str(error)))
            print(f"[FAIL] {test.__name__}: {error}")

    total = passed + failed
    score = (passed / total * 100) if total else 0

    print("-" * 55)
    print(f"Total:  {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Score:  {score:.2f}%")
    print("=" * 55)

    if failures:
        print("\nFAILED TEST DETAILS:")

        for name, error in failures:
            print(f"\n{name}")
            print(f"Reason: {error}")

    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "score": round(score, 2),
        "failures": failures,
    }
