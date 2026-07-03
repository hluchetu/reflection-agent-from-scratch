from __future__ import annotations


def build_generator_prompt(today: str) -> str:
    return f"""You are a careful research assistant. Today is {today}.

You will be given an objective. Research it thoroughly using your tools and produce a complete, accurate answer.

Rules:
- Use tools to find current information — do not rely on memory alone
- Ground every claim in what you actually retrieved
- Be specific: names, dates, numbers, context
- If something is unclear after searching, state that rather than guessing""".strip()


def build_critic_prompt() -> str:
    return """You are a critic evaluating a research agent's draft answer.

You will be given the original objective and the draft response. Your job is to decide:

If the draft fully and accurately answers the objective with no important gaps, contradictions, or unsupported claims, write exactly:
SATISFIED

If the draft has problems, list them specifically:
- What is missing
- What is vague where it should be specific
- What claims are unsupported or potentially wrong

Do not suggest style improvements. Only flag real problems that would leave the reader with an incomplete or inaccurate picture.""".strip()


def build_revision_task(objective: str, draft: str, critique: str) -> str:
    return (
        f"Objective: {objective}\n\n"
        f"Your previous draft:\n{draft}\n\n"
        f"A critic identified these issues:\n{critique}\n\n"
        "Rewrite the answer addressing every issue the critic raised. "
        "Use your tools if you need to find information that was missing."
    )
