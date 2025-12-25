API Testing Framework (Python, QA Automation)

---

OVERVIEW

Custom Python-based API test framework built from scratch to understand API testing internals and test runner architecture prior to transitioning to PyTest.
Supports positive and negative tests, tag-based filtering, skip/xfail logic, JSON schema validation, reporting, and CI-friendly exit codes.

---

TECH STACK

* Python
* requests
* Custom test runner (pre-PyTest)

---

PROJECT STRUCTURE

runner.py             - Test orchestration and execution
requests_lib.py       - HTTP request wrappers (GET/POST/PUT/DELETE)
validators.py         - Status code and schema validation
config.py             - Environment configuration (BASE_URL)
endpoints.py          - API endpoint definitions

tests/

* test_positive.py    - Positive API test cases
* test_negative.py    - Negative API test cases

reports/

* report.json         - Machine-readable test report
* report.txt          - Human-readable test report

---

FEATURES

* Positive and negative API tests
* Tag-based filtering (smoke, posts, todos, negative)
* Skip support (skip tag)
* Expected failure support (xfail tag)
* Status code validation
* JSON schema validation
* JSON and TXT test reports
* Fail-fast execution mode
* CI-compatible exit codes

---

CONFIGURATION

The base API URL is configured via environment variable:

BASE_URL=[https://jsonplaceholder.typicode.com](https://jsonplaceholder.typicode.com)

If not set, the default value is used.

---

HOW TO RUN

Install dependencies:
pip install -r requirements.txt

Run the test suite:
python runner.py

Optional example with custom base URL:
BASE_URL=[https://jsonplaceholder.typicode.com](https://jsonplaceholder.typicode.com) python runner.py

---

TEST FILTERING

Test execution can be controlled via constants in runner.py:

RUN_MODE     - run positive, negative, or all tests
NAME_FILTER  - run tests matching name substring
TAG_FILTER   - include tests by tags
TAG_MATCH    - match any or all tags
FAIL_FAST    - stop execution on first failure

---

REPORTS

After execution, reports are generated automatically:

reports/report.json  - structured report for automation/CI
reports/report.txt   - human-readable summary

---

PURPOSE

This project was created to gain a deep understanding of:

* API testing fundamentals
* Test runner design
* Request/validation separation
* Result aggregation and reporting

It serves as a foundation project before transitioning to PyTest-based API automation.

---

