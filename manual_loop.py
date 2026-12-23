import os

from anthropic import Anthropic
from dotenv import load_dotenv

from tools import get_assignments, get_courses, get_today

load_dotenv(override=True)

MODEL = os.getenv("MODEL", "claude-sonnet-4-6")

tools = [
    {
        "name": "get_today",
        "description": "Return today's date as YYYY-MM-DD. Use it when the user gives a date without a year, or a relative date.",
        "input_schema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "get_courses", 
        "description": "Return all the courses the student is taking: name, lecturer, credits. Use it when the user asks about their courses, or when you need the exact name of a course.",
        "input_schema": {"type": "object","properties": {}, "required":[]},
    },
    {
        "name": "get_assignments",
        "description": "Return the assignments of one course, with due dates and weights. Use it when the user asks about assignments.",
        "input_schema": {
            "type": "object",
            "properties": {
                "course_name": {"type": "string", "description": "The exact course name, as returned by get_courses"},
            },
            "required": ["course_name"],
        },
    },
]

tools_impls = {
    "get_today": get_today,
    "get_courses": get_courses,
    "get_assignments": get_assignments,
}

client = Anthropic()

def run_with_tools(user_massage: str) -> str:
    messages = [{"role": "user", "content": user_massage}]
    llm_calls = 0
    total_input_tokens = 0

    while True:
        response = client.messages.create(
            model=MODEL, max_tokens=4096, tools=tools, messages=messages)
        llm_calls += 1
        total_input_tokens += response.usage.input_tokens

        tool_uses = [block for block in response.content if block.type == "tool_use"]
        print(f"--- round {llm_calls} ---")
        print("stop_reason: ", response.stop_reason)
        print("tools:       ", [(block.name, block.input) for block in tool_uses])
        print("input tokens:", response.usage.input_tokens)

        if response.stop_reason != "tool_use":
            print(f"=== LLM calls: {llm_calls}, total input tokens: {total_input_tokens}")
            return "".join(block.text for block in response.content if block.type == "text")

        messages.append({"role": "assistant", "content": response.content})
        tool_results = []
        for block in tool_uses:
            result = tools_impls[block.name](**block.input)
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": str(result),
            })
        messages.append({"role": "user", "content": tool_results})

if __name__ == "__main__":
    print("MODEL:", MODEL)
    for question in ["Which courses am I taking?",
                     "How many assignments do I have in total, across all courses?"]:
        print("\nUSER:", question)
        print("ANSWER:", run_with_tools(question))