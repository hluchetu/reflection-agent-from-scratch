from __future__ import annotations

from sophons.agents.agent import Agent
from sophons.integrations.models.deepseek import DeepSeekModel

from .critic import critique
from .generator import generate
from .state import ReflectionState

_MAX_ITERATIONS = 3


def run(
    objective: str,
    generator_agent: Agent,
    critic_model: DeepSeekModel,
    on_draft=None,
    on_critique=None,
) -> ReflectionState:
    state = ReflectionState(objective=objective)

    for iteration in range(_MAX_ITERATIONS):
        state.draft = generate(state, generator_agent)
        if callable(on_draft):
            on_draft(state.draft, iteration)

        feedback = critique(state, critic_model)
        if callable(on_critique):
            on_critique(feedback, iteration)

        if feedback.strip().upper().startswith("SATISFIED"):
            break

        state.critiques.append(feedback)

    state.response = state.draft
    return state
