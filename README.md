# course-assistant

A smart course assistant. It manages courses, assignments and notes in natural language, using tool calling.

## Files

| File | What it does |
|---|---|
| `tools.py` | The seven tools: read and write courses, assignments and notes |
| `manual_loop.py` | Stage 2: a manual tool calling loop with three read tools |
| `agent.py` | A LangChain agent (`create_agent`) with all seven tools |
| `data/` | The JSON data files |

## Installation

```
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows, activate with `.venv\Scripts\activate`.
On Mac, use `python3` in the first command.

## Choosing a model

Copy `.env.example` to `.env` and fill in one option:

- **Claude API:** set `ANTHROPIC_API_KEY`. The default model is `claude-sonnet-4-6`.
- **Local model (LM Studio):** use the three lines of option 2, and start the local server on port 1235.

The `.env` file is not uploaded to git.

## Running

```
python tools.py
python agent.py
python agent.py 1 6
```

- `python tools.py` checks the read tools, without an LLM.
- `python agent.py` runs all the requests. Numbers run only some of them.
- The agent saves to the files in `data/`. To go back to the committed data: `git restore data/`

## The manual loop

`manual_loop.py` calls the tools as regular functions, so it stopped working when `@tool` was added in stage 3. To run the stage 2 version:

```
git checkout 5310fa9
python manual_loop.py
git checkout main
```
