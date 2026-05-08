# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install
pip install -e .
pip install -e ".[dev]"   # includes pytest, black, isort, flake8, mypy
pip install -e ".[all]"   # includes optional search backends (tavily, serpapi)

# Test
pytest tests/ -v
pytest tests/test_specific.py::test_name -v   # single test

# Format & lint
black hello_agents/
isort hello_agents/
flake8 hello_agents/
mypy hello_agents/ --strict
```

## Architecture

**HelloAgents** is an educational multi-agent framework built on OpenAI's native API (compatible with many providers).

### Core Layer (`hello_agents/core/`)

- **`llm.py`** — `HelloAgentsLLM`: the single LLM wrapper. Auto-detects provider from env vars (API key format, base URL patterns, provider-specific keys). Exposes `invoke()` (blocking) and `stream_invoke()`/`stream_run()` (streaming iterator). Streaming is the default for agents.
- **`agent.py`** — Abstract `Agent` base class: maintains message history, system prompt, and defines `run()` / `stream_run()` interface.
- **`message.py`** — Pydantic `Message` model (role, content, timestamp, metadata). Serializes to `{"role": "...", "content": "..."}` for the OpenAI API.
- **`config.py`** — `HelloAgentsConfig`: global configuration passed to LLM and agents.

### Four Agent Paradigms (`hello_agents/agents/`)

| Agent | Pattern | How it works |
|-------|---------|-------------|
| `SimpleAgent` | Direct call | Single LLM call, maintains history |
| `ReActAgent` | Reason + Act | Iterative loop: Thought → Action → Observation; parses LLM output with regex to invoke tools |
| `ReflectionAgent` | Self-refinement | 3-phase loop: Execute → Reflect → Refine up to `max_iterations` |
| `PlanAndSolveAgent` | Decompose | Planner call generates a Python list of steps (parsed with AST); Executor runs each step sequentially |

### Tool System (`hello_agents/tools/`)

- **`base.py`** — Abstract `Tool`: implement `run(parameters: Dict)` and `get_parameters()`.
- **`registry.py`** — `ToolRegistry`: register Tool objects or plain Python functions; called by `ReActAgent` to dispatch actions.
- **`builtin/search.py`** — `SearchTool`: Tavily/SerpApi backends with auto-fallback; requires `TAVILY_API_KEY` or `SERPAPI_API_KEY`.
- **`builtin/calculator.py`** — `CalculatorTool`: safe math via AST evaluation (no `eval()`).
- **`chain.py`** / **`async_executor.py`** — Sequential and async tool execution.

### Configuration & Provider Detection

The LLM auto-detects provider in this order:
1. Provider-specific env var (e.g. `DEEPSEEK_API_KEY`, `DASHSCOPE_API_KEY`)
2. API key format prefix (`ms-` → ModelScope, etc.)
3. `base_url` domain pattern (localhost:11434 → Ollama, etc.)

Unified env vars work with any provider:
```
LLM_MODEL_ID=your-model
LLM_API_KEY=your-key
LLM_BASE_URL=your-base-url
LLM_TIMEOUT=60
```

See `docs/tutorials/CONFIGURATION.md` for the full provider table and `docs/tutorials/LOCAL_DEPLOYMENT_GUIDE.md` for local LLM setup.

### Typical Usage

```python
from hello_agents import HelloAgentsLLM, ReActAgent, ToolRegistry

llm = HelloAgentsLLM()                        # auto-detects provider
registry = ToolRegistry()
registry.register_function("search", "Web search", search_fn)

agent = ReActAgent(name="R", llm=llm, tool_registry=registry, max_steps=5)
result = agent.run("Research question here")
```

See `examples/chapter07_basic_setup.py` for a runnable demo of all four agent types.
