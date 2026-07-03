from __future__ import annotations

import datetime

from sophons.agents.agent import Agent
from sophons.integrations.tools import tavily_web_search
from sophons.integrations.models.deepseek import DeepSeekModel

from .config import settings
from .loop import run
from .prompts import build_generator_prompt
from .state import ReflectionState


def run_reflection(
    objective: str,
    on_draft=None,
    on_critique=None,
    on_after_model=None,
) -> ReflectionState:
    today = datetime.date.today().isoformat()

    generator_agent = Agent(
        model=DeepSeekModel(model="deepseek-reasoner", api_key=settings.deepseek_api_key, thinking=True),
        tools=[tavily_web_search(api_key=settings.tavily_api_key)],
        system_prompt=build_generator_prompt(today),
    )

    if on_after_model:
        generator_agent.add_hook(on_after_model)

    critic_model = DeepSeekModel(
        model="deepseek-reasoner",
        api_key=settings.deepseek_api_key,
        thinking=True,
    )

    return run(
        objective=objective,
        generator_agent=generator_agent,
        critic_model=critic_model,
        on_draft=on_draft,
        on_critique=on_critique,
    )
