# course-assistant

A course assistant that manages courses, assignments and notes using natural language.

The project is divided into two assignments:
- Assignment 1: Tool calling with Anthropic and LangChain.
- Assignment 2: MCP server and clients using HTTP and stdio.

## Files

| File | Description |
|---|---|
| `Assignments1/tools.py` | Seven tools for managing courses, assignments and notes |
| `Assignments1/manual_loop.py` | Manual tool calling loop with Anthropic |
| `Assignments1/agent.py` | LangChain agent that uses the tools directly |
| `Assignments2/mcp_server.py` | MCP server with seven tools over Streamable HTTP or stdio |
| `Assignments2/discover_tools.py` | Lists MCP tools, descriptions and input schemas |
| `Assignments2/mcp_loop.py` | Manual tool calling loop using MCP over HTTP |
| `Assignments2/agent.py` | LangChain chat agent with conversation history using MCPAdapter over stdio |
| `data/` | Shared JSON files for courses, assignments and notes |
| `requirements.txt` | Required Python packages |

## Installation

Run all commands from the project root (`course-assistant`). We tested the project with Python 3.12.

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### macOS and Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

In each new terminal, repeat only the activation command for your system.

## Model setup

If you don't already have a `.env` file, copy `.env.example` to `.env` in the project root.
For Claude, set `ANTHROPIC_API_KEY` in `.env` and keep the file out of Git.
The agents and manual loops use Claude Sonnet 4.6 by default.

Assignment 1 also supports a local model. For LM Studio, use option 2 in `.env.example` and start the local server on port 1235. Switch back to option 1 for Assignment 2.

## Assignment 1

Run the read-only tool checks without a model, then try the manual loop and the LangChain agent.

```bash
python Assignments1/tools.py
python Assignments1/manual_loop.py
python Assignments1/agent.py 1 6
```

Requests 1 and 6 list courses and upcoming deadlines. Running the agent without numbers runs all sample requests, including ones that can change the shared JSON files in `data/`.

## Assignment 2

### Discover tools and run the manual loop over HTTP

In terminal 1, start the MCP server and leave it running.

```bash
python -m Assignments2.mcp_server
```

In terminal 2, activate the same virtual environment and run these commands in order.

```bash
python -m Assignments2.discover_tools
python -m Assignments2.mcp_loop
```

The first command lists the seven tools at `http://localhost:8001/mcp`. The second asks Claude about assignments in Data Structures. Only the second command needs an API key.

### Chat with the agent over stdio

Stop the HTTP server with Ctrl+C in terminal 1. The agent starts its own server with the `stdio` argument.

```bash
python -m Assignments2.agent
```

Ask `What are the assignments in the AI-Driven Programming course?` and then `And when is the first one due?` in the same session. The agent prints the message count each turn. Type `exit` or `quit` to end the chat. Restarting clears the conversation history and keeps the data in `data/`.
