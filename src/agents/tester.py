from src.tools import run_tests

def tester_step(arena_state):
    result = run_tests(arena_state["current_code"], arena_state["tests"])
    arena_state["test_results"] = result
    return arena_state
