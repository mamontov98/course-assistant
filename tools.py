import json
from datetime import date, timedelta
from pathlib import Path



DATA_DIR = Path(__file__).parent / "data"



def get_today() -> str:
    """Use this tool when you need to know today's date."""
    return date.today().isoformat()

def get_courses() -> list | str:
    """Use this tool when you need to get all registered courses."""
    try:
        with open(DATA_DIR / "courses.json", "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return "Courses file not found."
    except json.JSONDecodeError:
        return "Invalid JSON format in courses file."



def get_assignments(course_name: str) -> list | str:
    """Use this tool when you need to get all assignments for a specific course."""

    courses = get_courses()

    if isinstance(courses, str):
        return courses  # Return the error message if courses could not be loaded

    course_exists = False

    for course in courses:
        if course.get("name") == course_name:
            course_exists = True
            break

    if not course_exists:
        return f"Course '{course_name}' not found."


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


def get_upcoming_deadlines(days: int) -> list | str:
    """Use this tool when you need to find assignments due within the next specified number of days."""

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

            if due_date >= today and due_date <= end_date:
                result.append(assignment)

        return result

    except FileNotFoundError:
        return "Assignments file not found."
    except json.JSONDecodeError:
        return "Invalid JSON format in assignments file."
    except ValueError:
        return "Invalid date format in assignments file."    



def add_course(name: str, lecturer: str, credits: int) -> str:
    """Use this tool when the user wants to add a new course."""

    courses = get_courses()

    if isinstance(courses, str):
        return courses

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


def add_assignment(course_name: str, title: str, due_date: str, weight: int) -> str:
    """Use this tool to add a new assignment to a course.
    The due date must be in YYYY-MM-DD format.
    """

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
        return "Invalid date format. Please use YYYY-MM-DD."
    except OSError:
        return "Failed to save the assignment."


def add_note(course_name: str, note: str) -> str:
    """Use this tool when the user wants to save a note for a specific course."""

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
            "note": note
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

    print("Testing tools.py functions:")
    print("-----------------------------")
    print("Today's date: ", get_today())
    print("-----------------------------")
    print("Registered courses: ", get_courses())
    print("-----------------------------")
    print("Assignments for 'AI-Driven Programming': ", get_assignments("AI-Driven Programming"))
    print("Assignments for 'Data Structures': ", get_assignments("Data Structures"))
    print("Assignments for 'Operating Systems': ", get_assignments("Operating Systems"))
    print("-----------------------------")
    print("Upcoming deadlines in 7 days: ", get_upcoming_deadlines(7))
    print("Upcoming deadlines in 30 days: ", get_upcoming_deadlines(30))
    print("Upcoming deadlines in -5 days: ", get_upcoming_deadlines(-5))
    print("-----------------------------")
    #print("Adding a new course: ", add_course("Machine Learning", "yossi", 3))    print("Updated courses: ", get_courses())
    print("-----------------------------")

    #print("Adding a new assignment: ", add_assignment("Machine Learning", "hw 1", "2027-01-10", 30))
    print("Updated assignments for 'Machine Learning': ", get_assignments("Machine Learning"))
    print("-----------------------------")
    #print("Adding a new note: ", add_note("Machine Learning", "check notes before test"))
