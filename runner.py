"""Isolated subprocess Python code runner for playground and challenge tests."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

from challenges import Challenge

MAX_OUTPUT_CHARS = 65_536
DEFAULT_TIMEOUT_SEC = 3.0


def _truncate(text: str, limit: int = MAX_OUTPUT_CHARS) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + "\n... [output truncated]"


def run_playground(code: str, stdin_data: str = "", timeout: float = DEFAULT_TIMEOUT_SEC) -> dict[str, Any]:
    """Execute freeform Python code in a fresh isolated subprocess."""
    if not code.strip():
        return {
            "status": "error",
            "stdout": "",
            "stderr": "No code provided.",
            "exit_code": 1,
            "duration_ms": 0.0,
        }

    with tempfile.TemporaryDirectory() as tmpdir:
        script_path = Path(tmpdir) / "main.py"
        script_path.write_text(code, encoding="utf-8")

        start = time.perf_counter()
        try:
            proc = subprocess.run(
                [sys.executable, "-I", "-u", str(script_path)],
                input=stdin_data,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=tmpdir,
            )
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            return {
                "status": "ok" if proc.returncode == 0 else "error",
                "stdout": _truncate(proc.stdout),
                "stderr": _truncate(proc.stderr),
                "exit_code": proc.returncode,
                "duration_ms": elapsed_ms,
            }
        except subprocess.TimeoutExpired as exc:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            stdout = exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
            return {
                "status": "timeout",
                "stdout": _truncate(stdout),
                "stderr": f"Execution timed out after {timeout:.1f}s.",
                "exit_code": -1,
                "duration_ms": elapsed_ms,
            }


_HARNESS_TEMPLATE = '''
import contextlib
import io
import json
import time
import traceback

USER_CODE = {user_code!r}
FUNCTION_NAME = {function_name!r}
TEST_CASES = {test_cases!r}

def main():
    namespace = {{}}
    try:
        exec(compile(USER_CODE, "<solution>", "exec"), namespace)
    except Exception:
        print(json.dumps({{
            "status": "compile_error",
            "error": traceback.format_exc(),
            "results": [],
        }}))
        return

    fn = namespace.get(FUNCTION_NAME)
    if not callable(fn):
        print(json.dumps({{
            "status": "compile_error",
            "error": f"Function '{{FUNCTION_NAME}}' was not defined.",
            "results": [],
        }}))
        return

    results = []
    for idx, tc in enumerate(TEST_CASES):
        args = json.loads(json.dumps(tc["args"]))
        expected = tc["expected"]
        buf = io.StringIO()
        start = time.perf_counter()
        try:
            with contextlib.redirect_stdout(buf):
                actual = fn(*args)
            elapsed = round((time.perf_counter() - start) * 1000, 3)
            passed = actual == expected
            results.append({{
                "index": idx + 1,
                "description": tc.get("description", ""),
                "hidden": tc.get("hidden", False),
                "passed": passed,
                "args": tc["args"],
                "expected": expected,
                "actual": actual,
                "stdout": buf.getvalue()[:4096],
                "error": None,
                "duration_ms": elapsed,
            }})
        except Exception:
            elapsed = round((time.perf_counter() - start) * 1000, 3)
            results.append({{
                "index": idx + 1,
                "description": tc.get("description", ""),
                "hidden": tc.get("hidden", False),
                "passed": False,
                "args": tc["args"],
                "expected": expected,
                "actual": None,
                "stdout": buf.getvalue()[:4096],
                "error": traceback.format_exc(),
                "duration_ms": elapsed,
            }})

    all_passed = all(r["passed"] for r in results)
    print(json.dumps({{
        "status": "passed" if all_passed else "failed",
        "error": None,
        "results": results,
    }}, default=repr))

if __name__ == "__main__":
    main()
'''


def run_challenge(
    challenge: Challenge,
    code: str,
    include_hidden: bool = False,
    timeout: float = DEFAULT_TIMEOUT_SEC,
) -> dict[str, Any]:
    """Execute user solution against challenge test cases in an isolated subprocess."""
    selected = [
        {
            "args": tc.args,
            "expected": tc.expected,
            "hidden": tc.hidden,
            "description": tc.description,
        }
        for tc in challenge.test_cases
        if include_hidden or not tc.hidden
    ]

    harness = _HARNESS_TEMPLATE.format(
        user_code=code,
        function_name=challenge.function_name,
        test_cases=selected,
    )

    with tempfile.TemporaryDirectory() as tmpdir:
        harness_path = Path(tmpdir) / "harness.py"
        harness_path.write_text(harness, encoding="utf-8")

        start = time.perf_counter()
        try:
            proc = subprocess.run(
                [sys.executable, "-I", "-u", str(harness_path)],
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=tmpdir,
            )
            total_ms = round((time.perf_counter() - start) * 1000, 2)
        except subprocess.TimeoutExpired:
            total_ms = round((time.perf_counter() - start) * 1000, 2)
            return {
                "status": "timeout",
                "error": f"Execution timed out after {timeout:.1f}s.",
                "results": [],
                "passed_count": 0,
                "total_count": len(selected),
                "duration_ms": total_ms,
            }

        if proc.returncode != 0 or not proc.stdout.strip():
            return {
                "status": "runtime_error",
                "error": _truncate(proc.stderr or "Execution failed with no output."),
                "results": [],
                "passed_count": 0,
                "total_count": len(selected),
                "duration_ms": total_ms,
            }

        try:
            payload = json.loads(proc.stdout.strip().splitlines()[-1])
        except json.JSONDecodeError:
            return {
                "status": "runtime_error",
                "error": _truncate(proc.stdout + "\n" + proc.stderr),
                "results": [],
                "passed_count": 0,
                "total_count": len(selected),
                "duration_ms": total_ms,
            }

        results = payload.get("results", [])
        # Redact details of hidden test cases on failure/pass if needed, keeping pass/fail + description
        sanitized_results = []
        for r in results:
            if r.get("hidden"):
                sanitized_results.append({
                    "index": r["index"],
                    "description": r.get("description") or f"Hidden Test #{r['index']}",
                    "hidden": True,
                    "passed": r["passed"],
                    "error": r.get("error"),
                    "duration_ms": r.get("duration_ms", 0.0),
                })
            else:
                sanitized_results.append(r)

        passed_count = sum(1 for r in sanitized_results if r.get("passed"))
        return {
            "status": payload.get("status", "failed"),
            "error": payload.get("error"),
            "results": sanitized_results,
            "passed_count": passed_count,
            "total_count": len(selected),
            "duration_ms": total_ms,
        }
