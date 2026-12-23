import os

from anthropic import Anthropic
from dotenv import load_dotenv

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
    {
        "name": "get_upcoming_deadlines",
        "description": "Return the assignments of all courses that are due from today until the given number of days from now, sorted by date. Use it when the user asks what is due soon, this week or this month.",
        "input_schema": {
            "type": "object",
            "properties": {
                "days": {"type": "integer", "description": "How many days ahead to look, 0 or more"},
            },
            "required": ["days"],
        },
    },
    {
        "name": "add_course",
        "description": "Add a new course to the course list. Use it only when the user explicitly asks to add a course.",
        "input_schema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "The course name"},
                "lecturer": {"type": "string", "description": "The lecturer's name"},
                "credits": {"type": "integer", "description": "Number of credits, more than 0"},
            },
            "required": ["name", "lecturer", "credits"],
        },
    },
    {
        "name": "add_assignment",
        "description": "Add a new assignment to a course. Use it only when the user explicitly asks to add an assignment.",
        "input_schema": {
            "type": "object",
            "properties": {
                "course_name": {"type": "string", "description": "The exact course name, as returned by get_courses"},
                "title": {"type": "string", "description": "The assignment title"},
                "due_date": {"type": "string", "description": "The full due date, in the format YYYY-MM-DD"},
                "weight": {"type": "integer", "description": "Percentage of the final grade, 0 to 100"},
            },
            "required": ["course_name", "title", "due_date", "weight"],
        },
    },
    {
        "name": "add_note",
        "description": "Save a free-text note about a course. Use it when the user wants to remember something about a course that is not an assignment.",
        "input_schema": {
            "type": "object",
            "properties": {
                "course_name": {"type": "string", "description": "The exact course name, as returned by get_courses"},
                "note": {"type": "string", "description": "The text of the note"},
            },
            "required": ["course_name", "note"],
        },
    },
]

tools_impls = {
    "get_today": get_today,
    "get_courses": get_courses,
    "get_assignments": get_assignments,
    "get_upcoming_deadlines": get_upcoming_deadlines,
    "add_course": add_course,
    "add_assignment": add_assignment,
    "add_note": add_note,
}

client = Anthropic()

# WHY THIS EXISTS: the local model (qwen3.8-27b) once answered "Done! Added..."
# without calling add_course, so nothing was saved. This prompt tells it not to
# report a save before the tool succeeds. It is meant to lower the risk, not a guarantee.
# TO REMOVE: delete SYSTEM_PROMPT and the "system=SYSTEM_PROMPT" argument
# in run_with_tools. Nothing else depends on it.
SYSTEM_PROMPT = (
    "You are a course assistant. "
    "Course data changes only when you call a tool. "
    "Never say that something was added or saved unless a tool call "
    "in this conversation returned success."
)

def run_with_tools(user_massage: str) -> str:
    messages = [{"role": "user", "content": user_massage}]
    llm_calls = 0
    total_input_tokens = 0

    while True:
        response = client.messages.create(
            model=MODEL, max_tokens=4096, system=SYSTEM_PROMPT,
            tools=tools, messages=messages)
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