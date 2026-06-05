"""
tracker.py — Grade Tracker Manager
=====================================
Manages a collection of Student objects and provides search,
filtering, persistence (JSON), and report-generation capabilities.

Author: Dhanush Varma K
"""

from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from student import GRADE_POINTS, Student


class GradeTracker:
    """Central manager for a collection of Student records.

    Provides CRUD operations, advanced search/filter, statistical
    analysis, and file-based persistence (JSON) for all student data.

    Attributes:
        _students (Dict[str, Student]): Internal mapping of student_id → Student.
    """

    def __init__(self) -> None:
        """Initialise an empty GradeTracker."""
        self._students: Dict[str, Student] = {}

    # ──────────────────────────────────────────────────────
    #  CRUD Operations
    # ──────────────────────────────────────────────────────

    def add_student(self, student: Student) -> None:
        """Add a student to the tracker.

        Args:
            student: The Student instance to add.

        Raises:
            ValueError: If a student with the same ID already exists.
        """
        if student.student_id in self._students:
            raise ValueError(
                f"Student with ID '{student.student_id}' already exists."
            )
        self._students[student.student_id] = student

    def remove_student(self, student_id: str) -> Student:
        """Remove and return a student by their ID.

        Args:
            student_id: The unique identifier of the student.

        Returns:
            The removed Student instance.

        Raises:
            KeyError: If no student with the given ID is found.
        """
        if student_id not in self._students:
            raise KeyError(f"No student found with ID '{student_id}'.")
        return self._students.pop(student_id)

    def get_student(self, student_id: str) -> Student:
        """Retrieve a student by their ID.

        Args:
            student_id: The unique identifier of the student.

        Returns:
            The matching Student instance.

        Raises:
            KeyError: If no student with the given ID is found.
        """
        if student_id not in self._students:
            raise KeyError(f"No student found with ID '{student_id}'.")
        return self._students[student_id]

    def get_all_students(self) -> List[Student]:
        """Return all students sorted alphabetically by name.

        Returns:
            A list of all Student instances.
        """
        return sorted(self._students.values(), key=lambda s: s.name.lower())

    @property
    def student_count(self) -> int:
        """Return the total number of tracked students."""
        return len(self._students)

    # ──────────────────────────────────────────────────────
    #  Search & Filter
    # ──────────────────────────────────────────────────────

    def search_students(self, query: str) -> List[Student]:
        """Search students by name using case-insensitive partial matching.

        Args:
            query: The search string (matched against student names).

        Returns:
            A list of matching Student instances.
        """
        query_lower = query.lower()
        return [
            s for s in self._students.values()
            if query_lower in s.name.lower()
        ]

    def filter_by_cgpa(
        self,
        min_cgpa: float = 0.0,
        max_cgpa: float = 10.0,
    ) -> List[Student]:
        """Filter students whose SGPA falls within a range (inclusive).

        Args:
            min_cgpa: Minimum SGPA threshold.
            max_cgpa: Maximum SGPA threshold.

        Returns:
            A filtered list of Student instances.
        """
        return [
            s for s in self._students.values()
            if min_cgpa <= s.calculate_sgpa() <= max_cgpa
        ]

    def filter_by_classification(self, classification: str) -> List[Student]:
        """Filter students by their grade classification.

        Args:
            classification: One of 'Distinction', 'First Class',
                'Second Class', 'Pass', or 'Fail' (case-insensitive).

        Returns:
            A filtered list of Student instances.
        """
        classification_lower = classification.lower()
        return [
            s for s in self._students.values()
            if s.get_grade_classification().lower() == classification_lower
        ]

    # ──────────────────────────────────────────────────────
    #  Statistics
    # ──────────────────────────────────────────────────────

    def get_class_statistics(self) -> Dict[str, Any]:
        """Compute aggregate statistics across all students.

        Returns:
            A dictionary containing:
                - total_students (int)
                - average_sgpa (float)
                - highest_sgpa (Tuple[float, Student])
                - lowest_sgpa (Tuple[float, Student])
                - classification_distribution (Dict[str, int])
                - branch_distribution (Dict[str, int])
                - grade_frequency (Dict[str, int])
        """
        students = list(self._students.values())
        if not students:
            return {
                "total_students": 0,
                "average_sgpa": 0.0,
                "highest_sgpa": (0.0, None),
                "lowest_sgpa": (0.0, None),
                "classification_distribution": {},
                "branch_distribution": {},
                "grade_frequency": {},
            }

        sgpas = [(s.calculate_sgpa(), s) for s in students]
        avg = round(sum(g for g, _ in sgpas) / len(sgpas), 2)
        highest = max(sgpas, key=lambda x: x[0])
        lowest = min(sgpas, key=lambda x: x[0])

        # Classification distribution
        class_dist: Dict[str, int] = {}
        for s in students:
            cls = s.get_grade_classification()
            class_dist[cls] = class_dist.get(cls, 0) + 1

        # Branch distribution
        branch_dist: Dict[str, int] = {}
        for s in students:
            branch_dist[s.branch] = branch_dist.get(s.branch, 0) + 1

        # Grade frequency across all subjects
        grade_freq: Dict[str, int] = {}
        for s in students:
            for subj in s.subjects:
                g = subj["grade"].upper()
                grade_freq[g] = grade_freq.get(g, 0) + 1

        return {
            "total_students": len(students),
            "average_sgpa": avg,
            "highest_sgpa": highest,
            "lowest_sgpa": lowest,
            "classification_distribution": class_dist,
            "branch_distribution": branch_dist,
            "grade_frequency": grade_freq,
        }

    # ──────────────────────────────────────────────────────
    #  Persistence (JSON)
    # ──────────────────────────────────────────────────────

    def save_to_file(self, filepath: str) -> None:
        """Persist all student data to a JSON file.

        Creates any intermediate directories as needed.

        Args:
            filepath: Destination file path (.json).
        """
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        data = {
            "metadata": {
                "version": "1.0",
                "last_saved": datetime.now().isoformat(),
                "total_students": self.student_count,
            },
            "students": [s.to_dict() for s in self.get_all_students()],
        }
        with open(filepath, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)

    def load_from_file(self, filepath: str) -> int:
        """Load student data from a JSON file.

        Existing students in the tracker are preserved; loaded students
        are added (or skipped if their ID already exists).

        Args:
            filepath: Source file path (.json).

        Returns:
            The number of students successfully loaded.

        Raises:
            FileNotFoundError: If the file does not exist.
            json.JSONDecodeError: If the file contains invalid JSON.
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Data file not found: {filepath}")

        with open(filepath, "r", encoding="utf-8") as fh:
            data = json.load(fh)

        students_data = data.get("students", [])
        loaded = 0
        for sd in students_data:
            student = Student.from_dict(sd)
            if student.student_id not in self._students:
                self._students[student.student_id] = student
                loaded += 1

        return loaded

    # ──────────────────────────────────────────────────────
    #  Report Generation
    # ──────────────────────────────────────────────────────

    def export_report(self, student_id: str, filepath: str) -> None:
        """Export a detailed text report for an individual student.

        Args:
            student_id: The unique identifier of the student.
            filepath: Destination text file path.

        Raises:
            KeyError: If no student with the given ID is found.
        """
        student = self.get_student(student_id)
        analytics = student.get_subject_analytics()
        sgpa = student.calculate_sgpa()
        classification = student.get_grade_classification()

        lines: List[str] = []
        lines.append("=" * 60)
        lines.append("       STUDENT GRADE REPORT")
        lines.append("       Generated: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        lines.append("=" * 60)
        lines.append("")
        lines.append(f"  Student ID   : {student.student_id}")
        lines.append(f"  Name         : {student.name}")
        lines.append(f"  Roll Number  : {student.roll_number}")
        lines.append(f"  Branch       : {student.branch}")
        lines.append(f"  Semester     : {student.semester}")
        lines.append("")
        lines.append("-" * 60)
        lines.append("  SUBJECTS & GRADES")
        lines.append("-" * 60)
        lines.append(f"  {'Subject':<30} {'Credits':>8} {'Grade':>8} {'GP':>6}")
        lines.append(f"  {'-' * 30} {'-' * 8} {'-' * 8} {'-' * 6}")

        for subj in student.subjects:
            gp = GRADE_POINTS.get(subj["grade"].upper(), 0)
            lines.append(
                f"  {subj['name']:<30} {subj['credits']:>8} "
                f"{subj['grade']:>8} {gp:>6}"
            )

        lines.append("")
        lines.append("-" * 60)
        lines.append("  PERFORMANCE SUMMARY")
        lines.append("-" * 60)
        lines.append(f"  Total Subjects      : {analytics['total_subjects']}")
        lines.append(f"  Total Credits       : {analytics['total_credits']}")
        lines.append(f"  SGPA                : {sgpa:.2f}")
        lines.append(f"  Classification      : {classification}")

        if analytics["highest_grade"]:
            lines.append(
                f"  Best Subject        : {analytics['highest_grade']['name']} "
                f"({analytics['highest_grade']['grade']})"
            )
        if analytics["lowest_grade"]:
            lines.append(
                f"  Needs Improvement   : {analytics['lowest_grade']['name']} "
                f"({analytics['lowest_grade']['grade']})"
            )

        lines.append("")
        lines.append("  GRADE DISTRIBUTION")
        for grade, count in sorted(analytics["grade_distribution"].items()):
            bar = "█" * (count * 4)
            lines.append(f"  {grade:>3} : {bar} ({count})")

        lines.append("")
        lines.append("=" * 60)
        lines.append("  Report generated by Student Grade Tracker v1.0")
        lines.append("  Developed by Dhanush Varma K")
        lines.append("=" * 60)

        os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else ".", exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))

    def generate_class_report(self, filepath: str) -> None:
        """Export a comprehensive class-wide report to a text file.

        Args:
            filepath: Destination text file path.
        """
        stats = self.get_class_statistics()
        students = self.get_all_students()

        lines: List[str] = []
        lines.append("=" * 70)
        lines.append("            CLASS GRADE REPORT")
        lines.append("            Generated: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        lines.append("=" * 70)
        lines.append("")

        # Overview
        lines.append("-" * 70)
        lines.append("  CLASS OVERVIEW")
        lines.append("-" * 70)
        lines.append(f"  Total Students      : {stats['total_students']}")
        lines.append(f"  Average SGPA        : {stats['average_sgpa']:.2f}")

        if stats["highest_sgpa"][1]:
            h_student = stats["highest_sgpa"][1]
            lines.append(
                f"  Highest SGPA        : {stats['highest_sgpa'][0]:.2f} "
                f"({h_student.name})"
            )
        if stats["lowest_sgpa"][1]:
            l_student = stats["lowest_sgpa"][1]
            lines.append(
                f"  Lowest SGPA         : {stats['lowest_sgpa'][0]:.2f} "
                f"({l_student.name})"
            )

        # Classification distribution
        lines.append("")
        lines.append("-" * 70)
        lines.append("  CLASSIFICATION DISTRIBUTION")
        lines.append("-" * 70)
        for cls_name, count in sorted(stats["classification_distribution"].items()):
            pct = (count / stats["total_students"]) * 100 if stats["total_students"] else 0
            bar = "█" * int(pct / 2)
            lines.append(f"  {cls_name:<15} : {bar} {count} ({pct:.1f}%)")

        # Branch distribution
        lines.append("")
        lines.append("-" * 70)
        lines.append("  BRANCH DISTRIBUTION")
        lines.append("-" * 70)
        for branch, count in sorted(stats["branch_distribution"].items()):
            lines.append(f"  {branch:<15} : {count} student(s)")

        # Individual summaries
        lines.append("")
        lines.append("-" * 70)
        lines.append("  INDIVIDUAL STUDENT SUMMARIES")
        lines.append("-" * 70)
        lines.append(
            f"  {'ID':<8} {'Name':<25} {'Branch':<8} "
            f"{'Sem':>4} {'SGPA':>6} {'Class':<15}"
        )
        lines.append(f"  {'-' * 8} {'-' * 25} {'-' * 8} {'-' * 4} {'-' * 6} {'-' * 15}")

        for s in students:
            sgpa = s.calculate_sgpa()
            cls_name = s.get_grade_classification()
            lines.append(
                f"  {s.student_id:<8} {s.name:<25} {s.branch:<8} "
                f"{s.semester:>4} {sgpa:>6.2f} {cls_name:<15}"
            )

        # Grade frequency
        lines.append("")
        lines.append("-" * 70)
        lines.append("  OVERALL GRADE FREQUENCY")
        lines.append("-" * 70)

        # Sort grades by grade point descending
        sorted_grades = sorted(
            stats["grade_frequency"].items(),
            key=lambda x: GRADE_POINTS.get(x[0], 0),
            reverse=True,
        )
        for grade, count in sorted_grades:
            bar = "█" * (count * 2)
            lines.append(f"  {grade:>3} : {bar} ({count})")

        lines.append("")
        lines.append("=" * 70)
        lines.append("  Report generated by Student Grade Tracker v1.0")
        lines.append("  Developed by Dhanush Varma K")
        lines.append("=" * 70)

        os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else ".", exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))

    # ──────────────────────────────────────────────────────
    #  Dunder Methods
    # ──────────────────────────────────────────────────────

    def __len__(self) -> int:
        """Return the number of tracked students."""
        return self.student_count

    def __contains__(self, student_id: str) -> bool:
        """Check if a student ID exists in the tracker."""
        return student_id in self._students

    def __repr__(self) -> str:
        """Return a developer-friendly representation."""
        return f"GradeTracker(students={self.student_count})"
