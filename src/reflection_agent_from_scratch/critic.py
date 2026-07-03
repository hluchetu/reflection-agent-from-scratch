from __future__ import annotations

from sophons.models.deepseek import DeepSeekModel
from sophons.types import Message

from .prompts import build_critic_prompt
from .state import ReflectionState


def critique(state: ReflectionState, model: DeepSeekModel) -> str:
    messages = [
        Message(role="system", content=build_critic_prompt()),
        Message(
            role="user",
            content=f"Objective: {state.objective}\n\nDraft answer:\n{state.draft}",
        ),
    ]
    return model.invoke(messages).content
