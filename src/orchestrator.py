import json
import os

from src.tools import run_tests
from src.agents.fixer import fixer_prompt
from src.agents.critic import critic_prompt
from src.llm_ollama import llm_ollama
from src.llm_utils import extract_python_code


def orchestrate(task_dir: str, llm_call=llm_ollama, max_iters=5):
    with open(os.path.join(task_dir, "description.md")) as f:
        desc = f.read()
    with open(os.path.join(task_dir, "buggy.py")) as f:
        code = f.read()
    with open(os.path.join(task_dir, "tests.py")) as f:
        tests = f.read()

    arena = {
        "desc": desc,
        "current_code": code,
        "tests": tests,
        "iteration": 0,
        "history": []
    }

    for i in range(1, max_iters+1):
        arena["iteration"] = i

        # TESTER
        tr = run_tests(arena["current_code"], arena["tests"])
        arena["test_results"] = tr
        arena["history"].append(tr)

        if tr["passed"]:
            arena["status"] = "solved"
            break

        # CRITIC
        c_prompt = critic_prompt(arena["desc"], arena["current_code"], tr["stderr"])
        critic_feedback = llm_call(c_prompt)

        # FIXER
        f_prompt = fixer_prompt(arena["desc"], arena["current_code"], tr["stderr"], critic_feedback)
        new_code = llm_call(f_prompt)
        arena["current_code"] = extract_python_code(new_code)

    else:
        arena["status"] = "failed"

    os.makedirs("results", exist_ok=True)
    with open("results/last_run.json", "w") as f:
        json.dump(arena, f, indent=2)

    return arena
