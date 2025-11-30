import tempfile, subprocess, os
from typing import Dict

def run_tests(code_str: str, tests_str: str, timeout: int = 5) -> Dict:
    with tempfile.TemporaryDirectory() as d:
        code_path = os.path.join(d, "solution.py")
        tests_path = os.path.join(d, "tests.py")
        with open(code_path, "w") as f:
            f.write(code_str)
        with open(tests_path, "w") as f:
            f.write(tests_str)

        try:
            proc = subprocess.run(
                ["python", tests_path],
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=d
            )
            passed = (proc.returncode == 0)
            return {
                "passed": passed,
                "stdout": proc.stdout,
                "stderr": proc.stderr
            }
        except Exception as e:
            return {"passed": False, "stderr": str(e)}
