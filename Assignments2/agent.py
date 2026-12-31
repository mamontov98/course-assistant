import sys
import asyncio
from pathlib import Path
from langchain.mcp import MCPAdapter
from langchain_anthropic import ChatAnthropic
from langchain.agents import create_agent

from dotenv import load_dotenv

load_dotenv()

SYSTEM_PROMPT = """You are a course assistant for a student.
You manage courses, assignments and notes, using only the tools you were given.
Never invent data: if you need information, get it from a tool.
Answer briefly."""



REQUESTS = {
    "1": "Which courses am I taking?",
    "2": "Add the course Ethics, lecturer Dr. David Shtater, 2 credits",
    "3": "Add an assignment 'Homework 1' to the Ethics course, due 15.1, weight 10",
    "4": "Add the Ethics course again",
    "4b": "Add the course Ethics again, lecturer Dr. David Shtater, 2 credits",
    "5": "Add an assignment 'Exercise 1' to the Operating Systems course, due 20.1, weight 5",
    "6": "What do I need to submit in the coming month?",
}
async def run_with_mcp():


    server_path = Path(__file__).parent / "mcp_server.py"
    config = {
        "mcpServers": {
            "courses": {
                "command": sys.executable,
                "args": [str(server_path), "stdio"]
            }
        }
    }
    async with MCPAdapter(config) as adapter:
        tools = await adapter.list_tools()

        model = ChatAnthropic(model="claude-sonnet-4-6")

        agent = create_agent(model, tools, system_prompt=SYSTEM_PROMPT)
        
        messages = []

        while True:
            user_message = input("\nYou: ")

            if user_message.lower() in ["exit", "quit"]:
                break

            messages.append({"role": "user", "content": user_message})    

            print(f"Messages sent: {len(messages)}")

            response = await agent.ainvoke({"messages": messages})

            messages = response["messages"]

            for message in messages:
                if message.type == "ai":
                    for call in message.tool_calls:
                        print(f"Tool name: {call['name']}")
                        print(f"Tool arguments: {call['args']}")

            print(f"\nLLM: {messages[-1].content}\n")


if __name__ == "__main__":
    asyncio.run(run_with_mcp())