def fixer_prompt(problem_desc, current_code, test_summary, critic_feedback):
    return f"""
You are Fixer Agent.
Fix the code so that tests pass.

Problem:
{problem_desc}

Current code:
{current_code}

Test errors:
{test_summary}

Critic feedback:
{critic_feedback}

Output ONLY the full corrected Python code.
"""
