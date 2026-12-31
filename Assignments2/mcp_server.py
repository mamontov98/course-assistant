import sys
import json
from datetime import date, timedelta
from pathlib import Path
from mcp.server import MCPServer


mcp = MCPServer("CourseAssistant")

DATA_DIR = Path(__file__).parent.parent / "data"

@mcp.tool()
def get_today() -> str:
    """Return today's date as YYYY-MM-DD.
    Use this tool when the user gives a date without a year,
    or a relative date such as tomorrow or next week.
    """
    return date.today().isoformat()


def load_courses() -> list | str:
    try:
        with open(DATA_DIR / "courses.json", "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return "Courses file not found."
    except json.JSONDecodeError:
        return "Invalid JSON format in courses file."

@mcp.tool()
def get_courses() -> list | str:
    """Return all registered courses: name, lecturer, credits.
    Use this tool when the user asks about their courses,
    or when you need the exact name of a course.
    """
    return load_courses()

@mcp.tool()
def get_assignments(course_name: str) -> list | str:
    """Return the assignments of one course, with due dates and weights.
    Use this tool when the user asks about the assignments of a specific course.
    course_name must be the exact name, as returned by get_courses.
    """

    courses = load_courses()

    if isinstance(courses, str):
        return courses

    course_exists = False

    for course in courses:
        if course.get("name") == course_name:
            course_exists = True
            break

    if not course_exists:
        available_courses = ", ".join(course.get("name", "") for course in courses)
        return f"Course '{course_name}' not found. Available courses: {available_courses}"

    try:
        with open(DATA_DIR / "assignments.json", "r", encoding="utf-8") as file:
            assignments = json.load(file)

        result = []

        for assignment in assignments:
            if assignment["course"] == course_name:
                result.append(assignment)

        return result

    except FileNotFoundError:
        return "Assignments file not found."
    except json.JSONDecodeError:
        return "Invalid JSON format in assignments file."


@mcp.tool()
def get_upcoming_deadlines(days: int) -> list | str:
    """Return assignments due within the next specified number of days,
    sorted by date. Use this tool when the user asks about upcoming deadlines.
    """

    if days < 0:
        return "Number of days cannot be negative."

    today = date.today()
    end_date = today + timedelta(days=days)

    try:
        with open(DATA_DIR / "assignments.json", "r", encoding="utf-8") as file:
            assignments = json.load(file)

        result = []

        for assignment in assignments:
            due_date = date.fromisoformat(assignment["due"])

            if today <= due_date <= end_date:
                result.append(assignment)

        return sorted(result, key=lambda assignment: date.fromisoformat(assignment["due"]))

    except FileNotFoundError:
        return "Assignments file not found."
    except json.JSONDecodeError:
        return "Invalid JSON format in assignments file."
    except ValueError:
        return "Invalid date format in assignments file."


@mcp.tool()
def add_course(name: str, lecturer: str, credits: int) -> str:
    """Add a new course to the course list.
    Use this tool only when the user explicitly asks to add a course.
    """

    if not name.strip():
        return "Course name cannot be empty."

    if credits <= 0:
        return "Credits must be a positive number."

    courses = load_courses()

    if isinstance(courses, str):
        return courses

    for course in courses:
        if course["name"] == name:
            return f"Course '{name}' already exists. It was not added."

    new_course = {
        "name": name,
        "lecturer": lecturer,
        "credits": credits
    }

    courses.append(new_course)

    try:
        with open(DATA_DIR / "courses.json", "w", encoding="utf-8") as file:
            json.dump(courses, file, indent=4, ensure_ascii=False)

        return f"Course '{name}' added successfully."

    except OSError:
        return "Failed to save the course."



@mcp.tool()
def add_assignment(course_name: str, title: str, due_date: str, weight: int) -> str:
    """Add a new assignment to a course.
    Use this tool only when the user explicitly asks to add an assignment.
    course_name must be the exact name, as returned by get_courses.
    The due date must be in YYYY-MM-DD format.
    weight is the percentage of the final grade, 0 to 100.
    """

    if not 0 <= weight <= 100:
        return "Weight must be between 0 and 100."

    courses = load_courses()

    if isinstance(courses, str):
        return courses

    course_names = [course["name"] for course in courses]

    if course_name not in course_names:
        return f"Course '{course_name}' does not exist. The assignment was not added."

    try:
        date.fromisoformat(due_date)

        with open(DATA_DIR / "assignments.json", "r", encoding="utf-8") as file:
            assignments = json.load(file)

        new_assignment = {
            "course": course_name,
            "title": title,
            "due": due_date,
            "weight": weight
        }

        assignments.append(new_assignment)

        with open(DATA_DIR / "assignments.json", "w", encoding="utf-8") as file:
            json.dump(assignments, file, indent=4, ensure_ascii=False)

        return f"Assignment '{title}' added to course '{course_name}' successfully."

    except FileNotFoundError:
        return "Assignments file not found."
    except json.JSONDecodeError:
        return "Invalid JSON format in assignments file."
    except ValueError:
        return "Invalid date format in assignments file."
    except OSError:
        return "Failed to save the assignment."

@mcp.tool()
def add_note(course_name: str, note: str) -> str:
    """Save a free-text note about a course.
    Use this tool when the user wants to remember something
    about a course that is not an assignment.
    """

    notes_file = DATA_DIR / "notes.json"

    try:
        if notes_file.exists():
            with open(notes_file, "r", encoding="utf-8") as file:
                notes = json.load(file)
        else:
            notes = []

        if not isinstance(notes, list):
            return "Invalid notes file structure."

        new_note = {
            "course": course_name,
            "note": note,
            "created": date.today().isoformat()
        }

        notes.append(new_note)

        with open(notes_file, "w", encoding="utf-8") as file:
            json.dump(notes, file, indent=4, ensure_ascii=False)

        return f"Note added to course '{course_name}' successfully."

    except json.JSONDecodeError:
        return "Invalid JSON format in notes file."
    except OSError:
        return "Failed to read or save the notes file."





if __name__ == "__main__":
    transport = sys.argv[1] if len(sys.argv) > 1 else "streamable-http"

    if transport == "stdio":
        mcp.run(transport="stdio")
    else:
        mcp.run(transport="streamable-http", host="localhost", port=8001)



