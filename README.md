# Reflection Agent From Scratch

A reflection agent built from scratch on top of [Sophons](https://github.com/hluchetu/sophons).

Part of the **Architecture Patterns Behind AI Agents** series — read the companion article: [Reflection: The Agent That Checks Its Own Work](https://hluchetu.com/articles/agent-patterns-reflection).

## What this is

A ReAct agent runs forward until the loop ends. A planning agent runs forward until the plan is done. Neither one looks back. If the final answer is confidently wrong — built on a stale source, a missed detail, or a false assumption — there is no mechanism to catch it.

This agent adds a critic loop on top of the generator:

1. **Generator** — takes the user goal, researches with tools, and produces a draft answer
2. **Critic** — reads the objective and the draft, decides whether the answer is complete and accurate
3. **Revise loop** — if the critic finds issues, the generator revises the draft using the critique as a guide
4. **Repeat** — up to a maximum number of iterations, then the best draft becomes the final answer

The key insight from [Reflexion (Shinn et al., 2023)](https://arxiv.org/abs/2303.11366): verbal self-critique is a form of reinforcement learning. The agent improves not by updating weights, but by reading its own feedback and trying again.

## Architecture

```
User goal
    │
    ▼
┌───────────┐
│ Generator │  DeepSeek Reasoner + web_search — produces a draft answer
└─────┬─────┘
      │  draft
      ▼
┌────────┐
│ Critic │  DeepSeek Reasoner — evaluates draft against the objective
└───┬────┘
    │
    ├── SATISFIED ──▶ done
    │
    └── ISSUES ──▶ Generator revises using critique
                        │
                        └── loop (max 3 iterations)
```

**State at every point:**
- `objective` — the original user goal, never changes
- `draft` — the current best answer, updated after each revision
- `critiques` — list of feedback strings from each critic pass
- `response` — set to the final draft when the loop ends

## Models

- **Generator**: `deepseek-reasoner` — chain-of-thought reasoning, runs a full ReAct loop with tools to produce a grounded draft
- **Critic**: `deepseek-chat` — fast evaluation model, reads the draft and the objective, identifies gaps, contradictions, or unsupported claims

The critic does not need deep reasoning — it only reads and judges. Using a faster model here cuts latency without affecting output quality.

## Tools

Web search is provided by [Tavily](https://tavily.com) via the `sophons.integrations.tools` integration. Only the generator has access to tools — the critic only reads what the generator already produced.

## Setup

```bash
git clone https://github.com/hluchetu/reflection-agent-from-scratch
cd reflection-agent-from-scratch
uv sync
```

Copy `.env.example` to `.env` and add your keys:

```bash
cp .env.example .env
```

```env
DEEPSEEK_API_KEY=your_key_here
TAVILY_API_KEY=your_key_here
```

## Run

```bash
uv run reflection-chat
```

Show the model's reasoning with:

```bash
uv run reflection-chat --thinking
```

## How it differs from Planning

| | Planning | Reflection |
|---|---|---|
| Core loop direction | Forward — works through a task list | Forward then back — generates, critiques, revises |
| Catches wrong answers | No — the plan completing does not mean the answer is correct | Yes — the critic evaluates the draft before it becomes final |
| Extra model calls | One upfront (planner) + one after each step (update) | One per iteration (critic) |
| Best for | Multi-step goals that need coordination | Any goal where answer quality matters more than speed |
| Composable with | ReAct (executor runs its own loop) | Planning (add a critic pass after the plan completes) |

## Related

- [ReAct From Scratch](https://github.com/hluchetu/ReAct-from-scratch) — the base loop
- [Planning Agent From Scratch](https://github.com/hluchetu/planning-agent-from-scratch) — the previous pattern in the series
- [Sophons](https://github.com/hluchetu/sophons) — the agent SDK powering all three
- [Architecture Patterns Behind AI Agents](https://hluchetu.com/articles/agent-patterns-intro) — the full series
