def critic_prompt(problem_desc, current_code, test_summary):
    return f"""
You are Critic Agent. Give a 1-sentence feedback on why tests failed.

Problem:
{problem_desc}

Code:
{current_code}

Test errors:
{test_summary}

Respond with ONE sentence.
"""
