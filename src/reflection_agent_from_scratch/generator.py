from __future__ import annotations

from sophons.agents.agent import Agent

from .prompts import build_revision_task
from .state import ReflectionState


def generate(state: ReflectionState, agent: Agent) -> str:
    if state.critiques:
        task = build_revision_task(state.objective, state.draft, state.critiques[-1])
    else:
        task = state.objective

    return agent(task).message
