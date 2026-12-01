"""Automated tests for Ophidia backend and code runner."""

import unittest

from starlette.testclient import TestClient

from app import app
from runner import run_playground


class TestPyForgeApp(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.client = TestClient(app)

    def test_index_serves_html(self) -> None:
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        self.assertIn("Ophidia", res.text)

    def test_health(self) -> None:
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["status"], "ok")
        self.assertTrue(data["python_version"])

    def test_list_and_get_challenge(self) -> None:
        res = self.client.get("/api/challenges")
        self.assertEqual(res.status_code, 200)
        challenges = res.json()["challenges"]
        self.assertGreaterEqual(len(challenges), 5)

        detail = self.client.get("/api/challenges/two-sum")
        self.assertEqual(detail.status_code, 200)
        body = detail.json()
        self.assertEqual(body["id"], "two-sum")
        # Only visible test cases should be exposed
        self.assertEqual(len(body["test_cases"]), 2)
        self.assertEqual(body["total_tests"], 4)

    def test_challenge_not_found(self) -> None:
        res = self.client.get("/api/challenges/does-not-exist")
        self.assertEqual(res.status_code, 404)

    def test_challenge_run_and_submit_pass(self) -> None:
        solution = (
            "def two_sum(nums, target):\n"
            "    seen = {}\n"
            "    for i, n in enumerate(nums):\n"
            "        if target - n in seen:\n"
            "            return [seen[target - n], i]\n"
            "        seen[n] = i\n"
            "    return []\n"
        )
        run_res = self.client.post("/api/challenges/two-sum/run", json={"code": solution})
        self.assertEqual(run_res.status_code, 200)
        run_data = run_res.json()
        self.assertEqual(run_data["status"], "passed")
        self.assertEqual(run_data["passed_count"], 2)
        self.assertEqual(run_data["total_count"], 2)

        sub_res = self.client.post("/api/challenges/two-sum/submit", json={"code": solution})
        self.assertEqual(sub_res.status_code, 200)
        sub_data = sub_res.json()
        self.assertEqual(sub_data["status"], "passed")
        self.assertEqual(sub_data["passed_count"], 4)
        self.assertEqual(sub_data["total_count"], 4)

    def test_challenge_wrong_solution_and_syntax_error(self) -> None:
        wrong = "def two_sum(nums, target):\n    return [0, 0]\n"
        res = self.client.post("/api/challenges/two-sum/run", json={"code": wrong})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["status"], "failed")

        bad_syntax = "def two_sum(nums, target)\n    return []\n"
        err_res = self.client.post("/api/challenges/two-sum/run", json={"code": bad_syntax})
        self.assertEqual(err_res.status_code, 200)
        self.assertEqual(err_res.json()["status"], "compile_error")
        self.assertIn("SyntaxError", err_res.json()["error"])

    def test_playground_execution_and_stdin(self) -> None:
        res = self.client.post(
            "/api/playground/run",
            json={
                "code": "import sys\nvals = [int(x) for x in sys.stdin.read().split()]\nprint(sum(vals))\n",
                "stdin": "3 4 5",
            },
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["status"], "ok")
        self.assertEqual(data["stdout"].strip(), "12")
        self.assertEqual(data["exit_code"], 0)

    def test_playground_timeout(self) -> None:
        result = run_playground("while True:\n    pass\n", timeout=0.5)
        self.assertEqual(result["status"], "timeout")
        self.assertIn("timed out", result["stderr"].lower())


if __name__ == "__main__":
    unittest.main()
