# runner.py

# --- Filters --

FAIL_FAST = False # Run tests untill the end or until the first fail (False | True)
RUN_MODE = "all"  # Define test scope by run mode ("all" | "positive" | "negative")
NAME_FILTER = "" # Define test scope by name in test name (if "" - test all)

TAG_FILTER = []   # e.g. ["smoke"] or ["smoke", "todos"]; empty = no tag filtering
TAG_MATCH = "all" # "any" | "all"
SKIP_TAG = "skip" # exclude tests marked with ["skip"], regardless of filters
XFAIL_TAG = "xfail" # test must fail to be considered passed (expected failure)


# --- Imports ---

from requests_lib import do_get, do_post, do_put, do_delete
from validators import validate_status, validate_schema
from tests.test_positive import positive_tests
from tests.test_negative import negative_tests
from config import BASE_URL

import os
import sys
import logging
import json
import time 
from datetime import datetime, timezone

# --- Reporting paths definitions ---

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
REPORTS_DIR = os.path.join(PROJECT_ROOT, "reports")
os.makedirs(REPORTS_DIR, exist_ok=True)

JSON_REPORT_PATH = os.path.join(REPORTS_DIR, "report.json")
TXT_REPORT_PATH  = os.path.join(REPORTS_DIR, "report.txt")


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)


# --- Helper functions  ---    

def write_text_report(results, report_path): # Text report function
    """
    Writes a human-readable test report to a .txt file.

    results: list of dicts, each like:
        {"name": str, "method": str, "url": str, "passed": bool}
    report_path: full path to output file, e.g. .../reports/report.txt
    """
    total = len(results)
    passed = 0
    failed = 0
    failed_tests = []

    for item in results:
        if item["passed"]:
            passed += 1
        else:
            failed += 1
            failed_tests.append(item)

    with open(report_path, "w", encoding="utf-8") as f:  # IMPORTANT: open() must use report_path (the function argument)
        f.write("API Test Report\n")
        f.write("=" * 30 + "\n")
        f.write(f"Total tests: {total}\n")
        f.write(f"Passed: {passed}\n")
        f.write(f"Failed: {failed}\n\n")

        if failed_tests:
            f.write("FAILED TESTS:\n")
            for t in failed_tests:
                reason_text = "; ".join(t["reasons"]) if t["reasons"] else "no reason"
                f.write(f"- {t['name']} ({t['method']} {t['url']} | "f"expected: {t['expected_status']}, actual: {t['actual_status']} | "f"reason: {reason_text})\n")
        else:
            f.write("All tests passed.\n")


def matches_tags(test: dict) -> bool: # Filter function
    test_tags = test.get("tags", []) or []

    if SKIP_TAG in test_tags:
        return False

    if not TAG_FILTER:
        return True
    
    if TAG_MATCH == "all":
        return all(tag in test_tags for tag in TAG_FILTER)

    return any(tag in test_tags for tag in TAG_FILTER)  # default: "any"


# --- Core function (RUN SINGLE TEST) ---

def run_single_test(test: dict):
    """
    Runs a single test dict from test_positive.py and test_negative.py

    Returns:
        True if test passed, False if failed.
    """
    name = test["name"]
    method = test["method"]
    raw_url = test["url"]

    if raw_url.startswith("http"):
        url = raw_url
    else:
        url = BASE_URL + raw_url

    expected_status = test["expected_status"]
    schema = test["schema"]
    payload = test["payload"]
    headers = test["headers"]

    logger.info(f"Starting test: {name} ({method} {url})")
    print("\n--- Running:", name, "---")
    print("Method:", method)
    print("URL:", url)

    started_at = datetime.now(timezone.utc).isoformat() # Get current UTC time
    t0 = time.perf_counter() # Start timer (measure execution duration)

    details = {
    "name": name,
    "method": method,
    "url": url,
    "passed": False,  # default
    "expected_status": expected_status,
    "actual_status": None,
    "reasons": [],
    "started_at": started_at,
    "duration_ms": None
}

    
    # 1) Send request

    if method == "GET":
        status, data = do_get(url, headers=headers)
    elif method == "POST":
        status, data = do_post(url, payload, headers=headers)
    elif method == "PUT":
        status, data = do_put(url, payload, headers=headers)
    elif method == "DELETE":
        status, data = do_delete(url, headers=headers)
    else:
        reason = f"Unknown HTTP method: {method}"
        details["reasons"].append(reason)
        details["duration_ms"] = int((time.perf_counter() - t0) * 1000)
        print(">> RESULT: FAIL")
        for r in details["reasons"]:
            print("FAIL:", r)
        logger.error(f"Unknown HTTP method: {method}")    
        return False, details


    details["actual_status"] = status     

    if status is None:
        reason = "Request failed (network / exception)"
        details["reasons"].append(reason)
        details["duration_ms"] = int((time.perf_counter() - t0) * 1000)
        print(">> RESULT: FAIL")
        for r in details["reasons"]:
            print("FAIL:", r)
        logger.error("Request failed (network / exception)")    
        return False, details

        
    # 2) Validate status code
    status_ok, status_reason = validate_status(status, expected_status)

    # 3) Validate schema (only if schema is provided)
    if schema is not None:
        schema_ok, schema_reasons = validate_schema(data, schema)
    else:
        schema_ok, schema_reasons = True, []


    test_passed = status_ok and schema_ok

    test_tags = test.get("tags", []) or []
    is_xfail = XFAIL_TAG in test_tags

    # Effective pass/fail for suite:
    # - normal test: must pass
    # - xfail test: must fail to be considered "passed"
    if is_xfail:
        if test_passed:
            # unexpected pass (xpass)
            details["passed"] = False
            details["reasons"].append("unexpected pass (xpass)")
            print(">> RESULT: FAIL (XPASS)")
        else:
            # expected failure
            details["passed"] = True
            details["reasons"].append("expected failure (xfail)")
            print(">> RESULT: PASS (XFAIL)")
    else:
        details["passed"] = test_passed
        if test_passed:
            print(">> RESULT: PASS")
        else:
            print(">> RESULT: FAIL")

    details["duration_ms"] = int((time.perf_counter() - t0) * 1000)

    return details["passed"], details


# --- Orchestration (RUN ALL TESTS) ---

def run_all_tests():
    """
    Runs all tests from test_positive.py, test_negative.py and prints summary.
    
    """
    
    if RUN_MODE == "positive":
        tests = positive_tests
    elif RUN_MODE == "negative":
        tests = negative_tests
    else:
        tests = positive_tests + negative_tests

    if NAME_FILTER:
        tests = [t for t in tests if NAME_FILTER.lower() in t["name"].lower()]

    tests = [t for t in tests if matches_tags(t)]

    passed = 0
    failed = 0
    results = []

    suite_started_at = datetime.now(timezone.utc).isoformat()
    suite_t0 = time.perf_counter()

    for t in tests:
        result, details = run_single_test(t)
        
         # Save per-test result into the report list
        results.append(details)

        if result:
            passed += 1
        else:
            failed += 1
            if FAIL_FAST:
                break


    total = passed + failed

    print("\n=== TEST SUITE SUMMARY ===")
    print("Passed:", passed)
    print("Failed:", failed)
    print("Total:", total)
    print("Report items:", len(results))

    if failed > 0:
        print("\nFAILED TESTS:")
        for item in results:
            if not item["passed"]:
                reasons = "; ".join(item["reasons"]) if item["reasons"] else "no reason"
                print(f"- {item['name']} ({item['method']} {item['url']}) -> {reasons}")


    logger.info(f"Suite finished. Passed={passed}, Failed={failed}, Total={total}")

    
    json_report_path = JSON_REPORT_PATH 
    txt_report_path = TXT_REPORT_PATH 

    # --- Suite-level metadata for report.json ---

    suite_duration_ms = int((time.perf_counter() - suite_t0) * 1000)

    report_payload = {
        "meta": {
            "base_url": BASE_URL,
            "started_at": suite_started_at,
            "duration_ms": suite_duration_ms,
            "passed": passed,
            "failed": failed,
            "total": total,
        },
        "results": results
    }

  
    # --- JSON report ---
    with open(json_report_path, "w", encoding="utf-8") as f:
        json.dump(report_payload, f, indent=2, ensure_ascii = False) 

    # --- Text report function call ---    
    write_text_report(results, txt_report_path)

    print(f"JSON report saved to: {json_report_path}")
    print(f"TXT report saved to:  {txt_report_path}")

    return failed


if __name__ == "__main__":
    failed = run_all_tests()

    sys.exit(1 if failed > 0 else 0)



