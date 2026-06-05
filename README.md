# 🎓 Student Grade Tracker CLI

A robust, interactive Command-Line Interface (CLI) application built in Python to manage student academic performance. This project demonstrates clean Object-Oriented Programming (OOP) principles, persistent data management using JSON, and complex logic for CGPA and SGPA calculation.

---

## ✨ Features

- **Full CRUD Operations**: Add, view, update, and remove student records interactively.
- **Advanced Calculations**: Automatically computes credit-weighted Semester GPA (SGPA) and Cumulative GPA (CGPA).
- **Grade Classification**: Automatically assigns classifications (Distinction, First Class, Second Class, Pass, Fail) based on the computed CGPA.
- **Subject-Wise Analytics**: Visualizes student performance using terminal-based ASCII bar charts.
- **Class Statistics**: Computes class-wide analytics including average, highest, and lowest CGPAs, along with grade distribution.
- **Persistent Storage**: Automatically saves and loads all data locally using JSON (`data/students.json`).
- **Beautiful Terminal UI**: Uses ANSI escape codes for a colorful, readable, and structured terminal experience with formatted tables.
- **Exporting**: Export individual student reports or full class reports directly to text files.

---

## 🛠️ Tech Stack

- **Language:** Python 3
- **Architecture:** Object-Oriented Programming (OOP)
- **Data Storage:** JSON (File I/O)
- **UI:** ANSI Escape Sequences for terminal styling

---

## 🚀 How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com/dhanushvarma21/grade-tracker.git
   cd grade-tracker
   ```

2. **Run the application:**
   *(Ensure you have Python 3 installed)*
   ```bash
   python main.py
   ```

3. **Interact with the Menu:**
   Use the on-screen numbered menu to explore the application. The repository comes pre-populated with 5 sample engineering student profiles to test the features right away!

---

## 📂 Project Structure

- `main.py` - The entry point containing the interactive menu and user input handling.
- `tracker.py` - The `GradeTracker` manager class handling all business logic, filtering, and JSON data persistence.
- `student.py` - The `Student` class containing individual attributes, grade calculation logic, and analytics generation.
- `utils.py` - Helper module for UI rendering, input validation, colored text, and ASCII charts.
- `data/students.json` - The local database file storing serialized student objects.

---

*Developed by Dhanush Varma Kucharlapati.*
