import os
import sys

from dotenv import load_dotenv
from langchain.agents import create_agent

from tools import (
    add_assignment,
    add_course,
    add_note,
    get_assignments,
    get_courses,
    get_today,
    get_upcoming_deadlines,
)

load_dotenv(override=True)

MODEL = os.getenv("MODEL", "claude-sonnet-4-6")

SYSTEM_PROMPT = """You are a course assistant for a student.
You manage courses, assignments and notes, using only the tools you were given.
Never invent data: if you need information, get it from a tool.
Answer briefly."""

TOOLS = [
    get_today,
    get_courses,
    get_assignments,
    get_upcoming_deadlines,
    add_course,
    add_assignment,
    add_note,
]

REQUESTS = {
    "1": "Which courses am I taking?",
    "2": "Add the course Ethics, lecturer Dr. David Shtater, 2 credits",
    "3": "Add an assignment 'Homework 1' to the Ethics course, due 15.1, weight 10",
    "4": "Add the Ethics course again",
    "4b": "Add the course Ethics again, lecturer Dr. David Shtater, 2 credits",
    "5": "Add an assignment 'Exercise 1' to the Operating Systems course, due 20.1, weight 5",
    "6": "What do I need to submit in the coming month?",
    "7": "What are the assignments in the AI-Driven Programming course?",
    "8": "And when is the first one due?",
}

agent = create_agent (
    model=f"anthropic:{MODEL}",
    tools=TOOLS,
    system_prompt=SYSTEM_PROMPT,
)

def ask(user_message: str) -> None:
    print("\nUSER:", user_message)
    result = agent.invoke({"messages": [{"role": "user", "content": user_message}]})

    llm_calls = 0
    for message in result["messages"]:
        if message.type == "ai":
            llm_calls += 1
            for call in message.tool_calls:
                print(f"    [LLM call {llm_calls}] {call['name']}({call['args']})")
        elif message.type == "tool":
            print("     ->", message.content)
    print("LLM calls:", llm_calls)
    print("ANSWER:", result["messages"][-1].text)

if __name__ == "__main__":
    print("MODEL:", MODEL)
    for number in sys.argv[1:] or REQUESTS:
        ask(REQUESTS[number])
