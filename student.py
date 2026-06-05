"""
student.py — Student Data Model
=================================
Encapsulates all student-related data and grade computations.
Demonstrates strong OOP principles including encapsulation,
class methods, property accessors, and clean serialization.

Author: Dhanush Varma K
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional


# ──────────────────────────────────────────────────────────
#  Grade-Point Mapping (10-point scale)
# ──────────────────────────────────────────────────────────

GRADE_POINTS: Dict[str, int] = {
    "O":  10,
    "A+": 9,
    "A":  8,
    "B+": 7,
    "B":  6,
    "C":  5,
    "D":  4,
    "F":  0,
}

VALID_GRADES: List[str] = list(GRADE_POINTS.keys())


class Student:
    """Represents an engineering student with enrolled subjects and grades.

    Attributes:
        student_id (str): Unique identifier for the student.
        name (str): Full name of the student.
        roll_number (str): University roll number.
        branch (str): Department / branch of study (e.g., CSE, IT, ECE).
        semester (int): Current semester number.
        subjects (List[Dict]): List of subject dictionaries, each containing
            'name' (str), 'credits' (int), and 'grade' (str).
    """

    def __init__(
        self,
        student_id: str,
        name: str,
        roll_number: str,
        branch: str,
        semester: int,
        subjects: Optional[List[Dict[str, Any]]] = None,
    ) -> None:
        """Initialise a Student instance.

        Args:
            student_id: Unique identifier for the student.
            name: Full name of the student.
            roll_number: University roll number.
            branch: Department / branch of study.
            semester: Current semester number (≥ 1).
            subjects: Optional pre-populated list of subject dicts.

        Raises:
            ValueError: If semester is less than 1.
        """
        if semester < 1:
            raise ValueError("Semester must be a positive integer.")

        self.student_id: str = student_id
        self.name: str = name
        self.roll_number: str = roll_number
        self.branch: str = branch
        self.semester: int = semester
        self.subjects: List[Dict[str, Any]] = subjects if subjects else []

    # ──────────────────────────────────────────────────────
    #  Subject Management
    # ──────────────────────────────────────────────────────

    def add_subject(self, name: str, credits: int, grade: str) -> None:
        """Add a new subject to the student's record.

        Args:
            name: Name of the subject.
            credits: Credit weight of the subject (positive integer).
            grade: Letter grade (must be one of VALID_GRADES).

        Raises:
            ValueError: If grade is invalid, credits < 1, or subject already exists.
        """
        grade = grade.upper()
        if grade not in GRADE_POINTS:
            raise ValueError(
                f"Invalid grade '{grade}'. Must be one of {VALID_GRADES}."
            )
        if credits < 1:
            raise ValueError("Credits must be a positive integer.")
        if any(s["name"].lower() == name.lower() for s in self.subjects):
            raise ValueError(f"Subject '{name}' already exists for this student.")

        self.subjects.append({
            "name": name,
            "credits": credits,
            "grade": grade,
        })

    def remove_subject(self, name: str) -> None:
        """Remove a subject from the student's record.

        Args:
            name: Name of the subject to remove (case-insensitive).

        Raises:
            ValueError: If the subject is not found.
        """
        for i, subject in enumerate(self.subjects):
            if subject["name"].lower() == name.lower():
                self.subjects.pop(i)
                return
        raise ValueError(f"Subject '{name}' not found.")

    def update_grade(self, subject_name: str, new_grade: str) -> None:
        """Update the grade of an existing subject.

        Args:
            subject_name: Name of the subject (case-insensitive).
            new_grade: The new letter grade to assign.

        Raises:
            ValueError: If grade is invalid or subject is not found.
        """
        new_grade = new_grade.upper()
        if new_grade not in GRADE_POINTS:
            raise ValueError(
                f"Invalid grade '{new_grade}'. Must be one of {VALID_GRADES}."
            )
        for subject in self.subjects:
            if subject["name"].lower() == subject_name.lower():
                subject["grade"] = new_grade
                return
        raise ValueError(f"Subject '{subject_name}' not found.")

    # ──────────────────────────────────────────────────────
    #  GPA Calculations
    # ──────────────────────────────────────────────────────

    def calculate_sgpa(self) -> float:
        """Calculate the Semester Grade Point Average (SGPA).

        Uses credit-weighted grade points:
            SGPA = Σ(credit_i × grade_point_i) / Σ(credit_i)

        Returns:
            The calculated SGPA rounded to two decimal places,
            or 0.0 if no subjects are enrolled.
        """
        if not self.subjects:
            return 0.0

        total_credits = sum(s["credits"] for s in self.subjects)
        if total_credits == 0:
            return 0.0

        weighted_sum = sum(
            s["credits"] * GRADE_POINTS.get(s["grade"].upper(), 0)
            for s in self.subjects
        )
        return round(weighted_sum / total_credits, 2)

    def calculate_cgpa(self, previous_sgpas: Optional[List[float]] = None) -> float:
        """Calculate the Cumulative Grade Point Average (CGPA).

        If *previous_sgpas* is provided, the CGPA is the simple average
        of all previous SGPAs plus the current semester's SGPA.
        Otherwise, the CGPA equals the current SGPA.

        Args:
            previous_sgpas: Optional list of SGPAs from earlier semesters.

        Returns:
            The calculated CGPA rounded to two decimal places.
        """
        current = self.calculate_sgpa()
        if not previous_sgpas:
            return current

        all_sgpas = list(previous_sgpas) + [current]
        return round(sum(all_sgpas) / len(all_sgpas), 2)

    # ──────────────────────────────────────────────────────
    #  Classification & Analytics
    # ──────────────────────────────────────────────────────

    def get_grade_classification(self) -> str:
        """Return a textual classification based on the current SGPA.

        Classification thresholds:
            >= 8.5 → Distinction
            >= 7.0 → First Class
            >= 6.0 → Second Class
            >= 5.0 → Pass
            <  5.0 → Fail

        Returns:
            A classification string.
        """
        sgpa = self.calculate_sgpa()
        if sgpa >= 8.5:
            return "Distinction"
        elif sgpa >= 7.0:
            return "First Class"
        elif sgpa >= 6.0:
            return "Second Class"
        elif sgpa >= 5.0:
            return "Pass"
        else:
            return "Fail"

    def get_subject_analytics(self) -> Dict[str, Any]:
        """Generate a detailed performance breakdown.

        Returns:
            A dictionary containing:
                - total_subjects (int)
                - total_credits (int)
                - sgpa (float)
                - highest_grade (dict): Subject dict with the highest grade.
                - lowest_grade (dict): Subject dict with the lowest grade.
                - grade_distribution (dict): Mapping of grade → count.
                - credit_distribution (dict): Mapping of grade → total credits.
                - subjects_above_avg (int): Count of subjects above average GP.
                - subjects_below_avg (int): Count of subjects below average GP.
        """
        if not self.subjects:
            return {
                "total_subjects": 0,
                "total_credits": 0,
                "sgpa": 0.0,
                "highest_grade": None,
                "lowest_grade": None,
                "grade_distribution": {},
                "credit_distribution": {},
                "subjects_above_avg": 0,
                "subjects_below_avg": 0,
            }

        sgpa = self.calculate_sgpa()

        # Determine highest and lowest grades
        sorted_subjects = sorted(
            self.subjects,
            key=lambda s: GRADE_POINTS.get(s["grade"].upper(), 0),
            reverse=True,
        )
        highest = sorted_subjects[0]
        lowest = sorted_subjects[-1]

        # Grade distribution
        grade_dist: Dict[str, int] = {}
        credit_dist: Dict[str, int] = {}
        for s in self.subjects:
            g = s["grade"].upper()
            grade_dist[g] = grade_dist.get(g, 0) + 1
            credit_dist[g] = credit_dist.get(g, 0) + s["credits"]

        # Above / below average
        above = sum(
            1
            for s in self.subjects
            if GRADE_POINTS.get(s["grade"].upper(), 0) >= sgpa
        )
        below = len(self.subjects) - above

        return {
            "total_subjects": len(self.subjects),
            "total_credits": sum(s["credits"] for s in self.subjects),
            "sgpa": sgpa,
            "highest_grade": highest,
            "lowest_grade": lowest,
            "grade_distribution": grade_dist,
            "credit_distribution": credit_dist,
            "subjects_above_avg": above,
            "subjects_below_avg": below,
        }

    # ──────────────────────────────────────────────────────
    #  Serialisation / Deserialisation
    # ──────────────────────────────────────────────────────

    def to_dict(self) -> Dict[str, Any]:
        """Serialise the student record to a plain dictionary.

        Returns:
            A JSON-compatible dictionary representation.
        """
        return {
            "student_id": self.student_id,
            "name": self.name,
            "roll_number": self.roll_number,
            "branch": self.branch,
            "semester": self.semester,
            "subjects": [dict(s) for s in self.subjects],
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Student":
        """Create a Student instance from a dictionary.

        Args:
            data: Dictionary with keys matching the constructor parameters.

        Returns:
            A new Student instance.

        Raises:
            KeyError: If required keys are missing.
        """
        return cls(
            student_id=data["student_id"],
            name=data["name"],
            roll_number=data["roll_number"],
            branch=data["branch"],
            semester=data["semester"],
            subjects=data.get("subjects", []),
        )

    # ──────────────────────────────────────────────────────
    #  Dunder Methods
    # ──────────────────────────────────────────────────────

    def __str__(self) -> str:
        """Return a human-readable summary of the student."""
        sgpa = self.calculate_sgpa()
        classification = self.get_grade_classification()
        return (
            f"{self.name} (ID: {self.student_id}) | "
            f"Roll: {self.roll_number} | "
            f"{self.branch} — Sem {self.semester} | "
            f"SGPA: {sgpa:.2f} [{classification}]"
        )

    def __repr__(self) -> str:
        """Return an unambiguous developer-oriented representation."""
        return (
            f"Student(student_id={self.student_id!r}, name={self.name!r}, "
            f"roll_number={self.roll_number!r}, branch={self.branch!r}, "
            f"semester={self.semester!r}, subjects={self.subjects!r})"
        )

    def __eq__(self, other: object) -> bool:
        """Check equality based on student_id."""
        if not isinstance(other, Student):
            return NotImplemented
        return self.student_id == other.student_id

    def __hash__(self) -> int:
        """Hash based on student_id for use in sets and dicts."""
        return hash(self.student_id)
