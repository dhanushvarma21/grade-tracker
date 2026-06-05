"""
main.py — Student Grade Tracker CLI Entry Point
==================================================
Interactive command-line interface for managing student
grade records with colorful output, analytics, and reporting.

Author: Dhanush Varma K

Usage:
    python main.py
"""

import os
import sys

from student import Student, VALID_GRADES, GRADE_POINTS
from tracker import GradeTracker
from utils import (
    BOLD, BLUE, CYAN, GRAY, GREEN, MAGENTA, RED, RESET, WHITE, YELLOW,
    clear_screen,
    confirm,
    format_cgpa_color,
    format_grade_color,
    get_float_input,
    get_int_input,
    get_valid_input,
    print_bar_chart,
    print_divider,
    print_error,
    print_header,
    print_info,
    print_key_value,
    print_menu,
    print_separator,
    print_sub_header,
    print_success,
    print_table,
    print_warning,
    print_welcome_banner,
)


# ──────────────────────────────────────────────────────────
#  Constants
# ──────────────────────────────────────────────────────────

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DATA_FILE = os.path.join(DATA_DIR, "students.json")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")


# ──────────────────────────────────────────────────────────
#  Helper: next available student ID
# ──────────────────────────────────────────────────────────

def _next_student_id(tracker: GradeTracker) -> str:
    """Generate the next available student ID (STU001, STU002, …).

    Args:
        tracker: The active GradeTracker instance.

    Returns:
        A string like 'STU006' that is not yet in use.
    """
    existing_ids = [s.student_id for s in tracker.get_all_students()]
    nums = []
    for sid in existing_ids:
        try:
            nums.append(int(sid.replace("STU", "")))
        except ValueError:
            pass
    next_num = max(nums, default=0) + 1
    return f"STU{next_num:03d}"


# ──────────────────────────────────────────────────────────
#  Auto-save wrapper
# ──────────────────────────────────────────────────────────

def _auto_save(tracker: GradeTracker) -> None:
    """Persist the current tracker state to the default JSON file.

    Args:
        tracker: The active GradeTracker instance.
    """
    try:
        tracker.save_to_file(DATA_FILE)
    except Exception as exc:
        print_error(f"Auto-save failed: {exc}")


# ══════════════════════════════════════════════════════════
#  Menu Actions
# ══════════════════════════════════════════════════════════


def action_add_student(tracker: GradeTracker) -> None:
    """Interactively add a new student with subjects and grades.

    Args:
        tracker: The active GradeTracker instance.
    """
    print_header("➕  Add New Student")

    student_id = _next_student_id(tracker)
    print_info(f"Auto-assigned ID: {BOLD}{student_id}{RESET}")

    name = get_valid_input("Student Name: ")
    if not name:
        return
    roll_number = get_valid_input("Roll Number: ")
    if not roll_number:
        return
    branch = get_valid_input("Branch (e.g., CSE, IT, ECE): ")
    if not branch:
        return
    semester = get_int_input("Semester (1-8): ", min_val=1, max_val=8)
    if semester is None:
        return

    student = Student(
        student_id=student_id,
        name=name,
        roll_number=roll_number,
        branch=branch.upper(),
        semester=semester,
    )

    # Add subjects
    print()
    print_info("Add subjects (type 'done' for subject name to finish):")
    print_info(f"Valid grades: {', '.join(VALID_GRADES)}")
    print()

    while True:
        subj_name = get_valid_input("  Subject Name (or 'done'): ")
        if not subj_name or subj_name.lower() == "done":
            break

        credits = get_int_input("  Credits (1-6): ", min_val=1, max_val=6)
        if credits is None:
            break

        grade = get_valid_input("  Grade: ", valid_options=VALID_GRADES)
        if not grade:
            break

        try:
            student.add_subject(subj_name, credits, grade.upper())
            print_success(f"Added '{subj_name}' ({grade.upper()}, {credits} cr)")
        except ValueError as e:
            print_error(str(e))

        print()

    if not student.subjects:
        print_warning("No subjects added. Student will have SGPA 0.0.")

    try:
        tracker.add_student(student)
        _auto_save(tracker)
        print()
        print_success(f"Student '{name}' added successfully!")
        print_info(f"SGPA: {student.calculate_sgpa():.2f} | "
                   f"Classification: {student.get_grade_classification()}")
    except ValueError as e:
        print_error(str(e))


def action_view_all_students(tracker: GradeTracker) -> None:
    """Display a formatted table of all tracked students.

    Args:
        tracker: The active GradeTracker instance.
    """
    print_header("📋  All Students")

    students = tracker.get_all_students()
    if not students:
        print_warning("No students in the system yet.")
        return

    headers = ["ID", "Name", "Roll No.", "Branch", "Sem", "SGPA", "Class"]
    rows = []
    for s in students:
        sgpa = s.calculate_sgpa()
        classification = s.get_grade_classification()
        rows.append((
            s.student_id,
            s.name,
            s.roll_number,
            s.branch,
            s.semester,
            f"{sgpa:.2f}",
            classification,
        ))

    print()
    print_table(headers, rows)
    print_info(f"Total students: {len(students)}")


def action_search_student(tracker: GradeTracker) -> None:
    """Search students by name with partial matching.

    Args:
        tracker: The active GradeTracker instance.
    """
    print_header("🔍  Search Student")

    query = get_valid_input("Search by name: ")
    if not query:
        return

    results = tracker.search_students(query)
    if not results:
        print_warning(f"No students found matching '{query}'.")
        return

    print_success(f"Found {len(results)} result(s):")
    print()

    headers = ["ID", "Name", "Roll No.", "Branch", "Sem", "SGPA"]
    rows = [
        (s.student_id, s.name, s.roll_number, s.branch, s.semester,
         f"{s.calculate_sgpa():.2f}")
        for s in results
    ]
    print_table(headers, rows)


def action_view_student_details(tracker: GradeTracker) -> None:
    """Show full analytics for a single student including bar charts.

    Args:
        tracker: The active GradeTracker instance.
    """
    print_header("📊  Student Details & Analytics")

    student_id = get_valid_input("Enter Student ID: ")
    if not student_id:
        return

    try:
        student = tracker.get_student(student_id.upper())
    except KeyError:
        print_error(f"No student found with ID '{student_id}'.")
        return

    analytics = student.get_subject_analytics()
    sgpa = student.calculate_sgpa()
    classification = student.get_grade_classification()

    # Basic info
    print()
    print_sub_header(f"  {student.name}")
    print()
    print_key_value("Student ID", student.student_id)
    print_key_value("Roll Number", student.roll_number)
    print_key_value("Branch", student.branch)
    print_key_value("Semester", student.semester)
    print_key_value("SGPA", format_cgpa_color(sgpa))
    print_key_value("Classification", classification)
    print()

    # Subjects table
    if student.subjects:
        print_sub_header("  Subjects & Grades")
        print()
        headers = ["Subject", "Credits", "Grade", "Grade Points"]
        rows = []
        for subj in student.subjects:
            gp = GRADE_POINTS.get(subj["grade"].upper(), 0)
            rows.append((
                subj["name"],
                subj["credits"],
                subj["grade"],
                gp,
            ))
        print_table(headers, rows, col_colors=[WHITE, CYAN, YELLOW, GREEN])
        print()

    # Analytics summary
    print_sub_header("  Performance Analytics")
    print()
    print_key_value("Total Subjects", analytics["total_subjects"])
    print_key_value("Total Credits", analytics["total_credits"])
    print_key_value("Above Avg Subjects", analytics["subjects_above_avg"])
    print_key_value("Below Avg Subjects", analytics["subjects_below_avg"])

    if analytics["highest_grade"]:
        h = analytics["highest_grade"]
        print_key_value("Best Subject",
                        f"{h['name']} ({format_grade_color(h['grade'])})")
    if analytics["lowest_grade"]:
        l = analytics["lowest_grade"]
        print_key_value("Needs Improvement",
                        f"{l['name']} ({format_grade_color(l['grade'])})")

    # Grade distribution bar chart
    if analytics["grade_distribution"]:
        # Sort by grade point descending
        sorted_dist = dict(
            sorted(
                analytics["grade_distribution"].items(),
                key=lambda x: GRADE_POINTS.get(x[0], 0),
                reverse=True,
            )
        )
        print_bar_chart(sorted_dist, "Grade Distribution")

    # Subject-wise grade points bar chart
    if student.subjects:
        subj_gp = {
            s["name"][:20]: GRADE_POINTS.get(s["grade"].upper(), 0)
            for s in student.subjects
        }
        print_bar_chart(subj_gp, "Subject-wise Grade Points")


def action_update_grades(tracker: GradeTracker) -> None:
    """Update grades for a student's subjects.

    Args:
        tracker: The active GradeTracker instance.
    """
    print_header("✏️  Update Student Grades")

    student_id = get_valid_input("Enter Student ID: ")
    if not student_id:
        return

    try:
        student = tracker.get_student(student_id.upper())
    except KeyError:
        print_error(f"No student found with ID '{student_id}'.")
        return

    print_info(f"Student: {student.name}")
    print()

    if not student.subjects:
        print_warning("This student has no subjects to update.")
        return

    # Show current subjects
    headers = ["#", "Subject", "Current Grade"]
    rows = [
        (i + 1, s["name"], s["grade"])
        for i, s in enumerate(student.subjects)
    ]
    print_table(headers, rows)
    print()

    print_info("Enter subject name and new grade (type 'done' to finish):")
    print_info(f"Valid grades: {', '.join(VALID_GRADES)}")
    print()

    while True:
        subj_name = get_valid_input("  Subject Name (or 'done'): ")
        if not subj_name or subj_name.lower() == "done":
            break

        new_grade = get_valid_input("  New Grade: ", valid_options=VALID_GRADES)
        if not new_grade:
            break

        try:
            student.update_grade(subj_name, new_grade.upper())
            print_success(f"Updated '{subj_name}' → {new_grade.upper()}")
        except ValueError as e:
            print_error(str(e))

        print()

    _auto_save(tracker)
    print()
    print_success("Grades updated successfully!")
    print_info(f"New SGPA: {student.calculate_sgpa():.2f} | "
               f"Classification: {student.get_grade_classification()}")


def action_remove_student(tracker: GradeTracker) -> None:
    """Remove a student from the tracker after confirmation.

    Args:
        tracker: The active GradeTracker instance.
    """
    print_header("🗑️  Remove Student")

    student_id = get_valid_input("Enter Student ID to remove: ")
    if not student_id:
        return

    try:
        student = tracker.get_student(student_id.upper())
    except KeyError:
        print_error(f"No student found with ID '{student_id}'.")
        return

    print_warning(f"You are about to remove: {student.name} ({student.student_id})")
    if confirm("Confirm removal? (y/n): "):
        tracker.remove_student(student_id.upper())
        _auto_save(tracker)
        print_success(f"Student '{student.name}' removed successfully.")
    else:
        print_info("Removal cancelled.")


def action_class_statistics(tracker: GradeTracker) -> None:
    """Display class-wide statistics and analytics.

    Args:
        tracker: The active GradeTracker instance.
    """
    print_header("📈  Class Statistics & Analytics")

    stats = tracker.get_class_statistics()
    if stats["total_students"] == 0:
        print_warning("No students in the system yet.")
        return

    print()
    print_sub_header("  Overview")
    print()
    print_key_value("Total Students", stats["total_students"])
    print_key_value("Average SGPA", format_cgpa_color(stats["average_sgpa"]))

    if stats["highest_sgpa"][1]:
        hs = stats["highest_sgpa"]
        print_key_value("Highest SGPA",
                        f"{format_cgpa_color(hs[0])}  "
                        f"{GRAY}({hs[1].name}){RESET}")
    if stats["lowest_sgpa"][1]:
        ls = stats["lowest_sgpa"]
        print_key_value("Lowest SGPA",
                        f"{format_cgpa_color(ls[0])}  "
                        f"{GRAY}({ls[1].name}){RESET}")

    # Classification distribution
    if stats["classification_distribution"]:
        print()
        print_bar_chart(
            stats["classification_distribution"],
            "Classification Distribution",
        )

    # Branch distribution
    if stats["branch_distribution"]:
        print_bar_chart(
            stats["branch_distribution"],
            "Branch Distribution",
        )

    # Grade frequency
    if stats["grade_frequency"]:
        sorted_freq = dict(
            sorted(
                stats["grade_frequency"].items(),
                key=lambda x: GRADE_POINTS.get(x[0], 0),
                reverse=True,
            )
        )
        print_bar_chart(sorted_freq, "Overall Grade Frequency")

    # SGPA leaderboard
    print()
    print_sub_header("  SGPA Leaderboard")
    print()
    students = sorted(
        tracker.get_all_students(),
        key=lambda s: s.calculate_sgpa(),
        reverse=True,
    )
    headers = ["Rank", "Name", "Branch", "SGPA", "Classification"]
    rows = [
        (
            i + 1,
            s.name,
            s.branch,
            f"{s.calculate_sgpa():.2f}",
            s.get_grade_classification(),
        )
        for i, s in enumerate(students)
    ]
    print_table(headers, rows)


def action_filter_students(tracker: GradeTracker) -> None:
    """Filter students by CGPA range or classification.

    Args:
        tracker: The active GradeTracker instance.
    """
    print_header("🔎  Filter Students")

    print()
    print_menu([
        ("1", "Filter by CGPA Range"),
        ("2", "Filter by Classification"),
    ])

    choice = get_valid_input("Select filter type: ", valid_options=["1", "2"])
    if not choice:
        return

    results = []

    if choice == "1":
        print()
        min_cgpa = get_float_input("Minimum CGPA (0-10): ", min_val=0.0, max_val=10.0)
        if min_cgpa is None:
            return
        max_cgpa = get_float_input("Maximum CGPA (0-10): ", min_val=0.0, max_val=10.0)
        if max_cgpa is None:
            return

        if min_cgpa > max_cgpa:
            print_error("Minimum CGPA cannot be greater than maximum.")
            return

        results = tracker.filter_by_cgpa(min_cgpa, max_cgpa)
        label = f"CGPA range [{min_cgpa:.1f} - {max_cgpa:.1f}]"

    else:
        print()
        classifications = ["Distinction", "First Class", "Second Class", "Pass", "Fail"]
        print_info(f"Options: {', '.join(classifications)}")
        cls_input = get_valid_input("Classification: ", valid_options=classifications)
        if not cls_input:
            return

        # Match case-insensitively
        matched = [c for c in classifications if c.lower() == cls_input.lower()]
        cls_name = matched[0] if matched else cls_input
        results = tracker.filter_by_classification(cls_name)
        label = f"Classification: {cls_name}"

    if not results:
        print_warning(f"No students found for {label}.")
        return

    print()
    print_success(f"Found {len(results)} student(s) for {label}:")
    print()

    headers = ["ID", "Name", "Branch", "SGPA", "Classification"]
    rows = [
        (
            s.student_id,
            s.name,
            s.branch,
            f"{s.calculate_sgpa():.2f}",
            s.get_grade_classification(),
        )
        for s in results
    ]
    print_table(headers, rows)


def action_export_student_report(tracker: GradeTracker) -> None:
    """Export a detailed report for a single student.

    Args:
        tracker: The active GradeTracker instance.
    """
    print_header("📄  Export Student Report")

    student_id = get_valid_input("Enter Student ID: ")
    if not student_id:
        return

    try:
        student = tracker.get_student(student_id.upper())
    except KeyError:
        print_error(f"No student found with ID '{student_id}'.")
        return

    os.makedirs(REPORTS_DIR, exist_ok=True)
    filename = f"report_{student.student_id}_{student.name.replace(' ', '_')}.txt"
    filepath = os.path.join(REPORTS_DIR, filename)

    try:
        tracker.export_report(student_id.upper(), filepath)
        print_success(f"Report exported successfully!")
        print_info(f"Location: {filepath}")
    except Exception as e:
        print_error(f"Failed to export report: {e}")


def action_export_class_report(tracker: GradeTracker) -> None:
    """Export a comprehensive class-wide report.

    Args:
        tracker: The active GradeTracker instance.
    """
    print_header("📑  Export Class Report")

    os.makedirs(REPORTS_DIR, exist_ok=True)
    filepath = os.path.join(REPORTS_DIR, "class_report.txt")

    try:
        tracker.generate_class_report(filepath)
        print_success("Class report exported successfully!")
        print_info(f"Location: {filepath}")
    except Exception as e:
        print_error(f"Failed to export report: {e}")


# ══════════════════════════════════════════════════════════
#  Main Loop
# ══════════════════════════════════════════════════════════

MENU_OPTIONS = [
    ("1", "Add New Student"),
    ("2", "View All Students"),
    ("3", "Search Student"),
    ("4", "View Student Details & Analytics"),
    ("5", "Update Student Grades"),
    ("6", "Remove Student"),
    ("7", "Class Statistics & Analytics"),
    ("8", "Filter Students"),
    ("9", "Export Student Report"),
    ("10", "Export Class Report"),
    ("0", "Exit"),
]


def main() -> None:
    """Run the Student Grade Tracker interactive CLI loop."""
    clear_screen()
    print_welcome_banner()

    tracker = GradeTracker()

    # Auto-load existing data
    if os.path.exists(DATA_FILE):
        try:
            loaded = tracker.load_from_file(DATA_FILE)
            print_success(f"Loaded {loaded} student(s) from saved data.")
        except Exception as e:
            print_warning(f"Could not load saved data: {e}")
    else:
        print_info("No existing data found. Starting fresh.")

    print()

    # Action dispatch table
    actions = {
        "1": action_add_student,
        "2": action_view_all_students,
        "3": action_search_student,
        "4": action_view_student_details,
        "5": action_update_grades,
        "6": action_remove_student,
        "7": action_class_statistics,
        "8": action_filter_students,
        "9": action_export_student_report,
        "10": action_export_class_report,
    }

    while True:
        print_menu(MENU_OPTIONS)
        choice = get_valid_input(
            f"Enter your choice {GRAY}[0-10]{RESET}: ",
            valid_options=[str(i) for i in range(11)],
        )

        if choice == "0":
            print()
            _auto_save(tracker)
            print_success("Data saved successfully.")
            print()
            print(f"  {MAGENTA}{BOLD}Thank you for using Student Grade Tracker!{RESET}")
            print(f"  {GRAY}Developed by Dhanush Varma K{RESET}")
            print()
            print_separator("═", 50, CYAN)
            print()
            break

        action = actions.get(choice)
        if action:
            try:
                action(tracker)
            except KeyboardInterrupt:
                print()
                print_info("Action cancelled.")
            except Exception as e:
                print_error(f"An unexpected error occurred: {e}")
        else:
            print_error("Invalid choice. Please try again.")

        print()
        input(f"  {GRAY}Press Enter to continue...{RESET}")
        clear_screen()
        print_welcome_banner()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n  {YELLOW}Goodbye! 👋{RESET}\n")
        sys.exit(0)
