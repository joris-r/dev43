"""Runs every test of this folder, shared among one process per core.
Run: python3 tests/run.py"""
import sys
import time
import unittest
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path


def tests_of(suite):
    """The tests of a suite, those of its nested suites included."""
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from tests_of(item)
        else:
            yield item


def run(name):
    """Runs one test; returns whether it passed, whether it was skipped, and its report."""
    result = unittest.TestResult()
    unittest.defaultTestLoader.loadTestsFromName(name).run(result)
    report = [f"FAIL: {test}\n{trace}" for test, trace in result.failures + result.errors]
    report += [f"FAIL: {test}\nunexpected success\n" for test in result.unexpectedSuccesses]
    return result.wasSuccessful(), bool(result.skipped), "\n".join(report)


def main():
    start = time.monotonic()
    loader = unittest.TestLoader()
    names = [test.id() for test in tests_of(loader.discover(str(Path(__file__).resolve().parent)))]
    if loader.errors or not names:
        print("\n".join(loader.errors) or "No test found.")
        return 1
    failed = skipped = 0
    with ProcessPoolExecutor() as pool:
        for passed, skip, report in pool.map(run, names):
            failed += not passed
            skipped += skip
            if not passed:
                print(report, flush=True)
    print(f"{len(names)} tests in {time.monotonic() - start:.0f} s: {failed} failed, {skipped} skipped")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
