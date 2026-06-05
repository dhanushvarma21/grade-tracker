"""
utils.py — Display Helpers & Utility Functions
================================================
Provides ANSI-colored output, ASCII tables, bar charts,
input validation, and a polished welcome banner for the
Student Grade Tracker CLI application.

Author: Dhanush Varma K
"""

import os
import sys


# ──────────────────────────────────────────────────────────
#  ANSI Color & Style Constants
# ──────────────────────────────────────────────────────────

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
ITALIC = "\033[3m"
UNDERLINE = "\033[4m"
BLINK = "\033[5m"
INVERSE = "\033[7m"

# Foreground Colors
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
WHITE = "\033[97m"
GRAY = "\033[90m"

# Background Colors
BG_RED = "\033[41m"
BG_GREEN = "\033[42m"
BG_YELLOW = "\033[43m"
BG_BLUE = "\033[44m"
BG_MAGENTA = "\033[45m"
BG_CYAN = "\033[46m"
BG_WHITE = "\033[47m"


# ──────────────────────────────────────────────────────────
#  Box-Drawing Characters
# ──────────────────────────────────────────────────────────

BOX_TL = "╔"
BOX_TR = "╗"
BOX_BL = "╚"
BOX_BR = "╝"
BOX_H = "═"
BOX_V = "║"
BOX_LT = "╠"
BOX_RT = "╣"
BOX_TT = "╦"
BOX_BT = "╩"
BOX_CROSS = "╬"

THIN_H = "─"
THIN_V = "│"
THIN_TL = "┌"
THIN_TR = "┐"
THIN_BL = "└"
THIN_BR = "┘"
THIN_LT = "├"
THIN_RT = "┤"
THIN_TT = "┬"
THIN_BT = "┴"
THIN_CROSS = "┼"


def clear_screen():
    """Clear the terminal screen in a cross-platform way."""
    os.system("cls" if os.name == "nt" else "clear")


def print_separator(char="─", length=60, color=GRAY):
    """Print a horizontal separator line.

    Args:
        char: The character used to draw the separator.
        length: Total width of the separator.
        color: ANSI color code for the separator.
    """
    print(f"{color}{char * length}{RESET}")


def print_header(text, width=60):
    """Print a fancy double-bordered header with centered text.

    Args:
        text: The header text to display.
        width: Total width of the header box.
    """
    inner = width - 2
    print()
    print(f"{CYAN}{BOLD}{BOX_TL}{BOX_H * inner}{BOX_TR}{RESET}")
    print(f"{CYAN}{BOLD}{BOX_V}{RESET} {YELLOW}{BOLD}{text:^{inner - 2}}{RESET} {CYAN}{BOLD}{BOX_V}{RESET}")
    print(f"{CYAN}{BOLD}{BOX_BL}{BOX_H * inner}{BOX_BR}{RESET}")


def print_sub_header(text, width=60):
    """Print a lighter sub-header with thin borders.

    Args:
        text: The sub-header text to display.
        width: Total width of the sub-header box.
    """
    inner = width - 2
    print(f"{BLUE}{THIN_TL}{THIN_H * inner}{THIN_TR}{RESET}")
    print(f"{BLUE}{THIN_V}{RESET} {WHITE}{BOLD}{text:<{inner - 2}}{RESET} {BLUE}{THIN_V}{RESET}")
    print(f"{BLUE}{THIN_BL}{THIN_H * inner}{THIN_BR}{RESET}")


def print_success(msg):
    """Print a success message with a green checkmark.

    Args:
        msg: The success message to display.
    """
    print(f"  {GREEN}{BOLD}✔ {msg}{RESET}")


def print_error(msg):
    """Print an error message with a red cross.

    Args:
        msg: The error message to display.
    """
    print(f"  {RED}{BOLD}✘ {msg}{RESET}")


def print_warning(msg):
    """Print a warning message with a yellow triangle.

    Args:
        msg: The warning message to display.
    """
    print(f"  {YELLOW}{BOLD}⚠ {msg}{RESET}")


def print_info(msg):
    """Print an informational message with a blue info icon.

    Args:
        msg: The informational message to display.
    """
    print(f"  {CYAN}ℹ {msg}{RESET}")


def print_table(headers, rows, col_colors=None):
    """Print a formatted ASCII table with colors and box-drawing borders.

    Args:
        headers: List of column header strings.
        rows: List of row tuples/lists, each matching the header count.
        col_colors: Optional list of ANSI color codes, one per column.
                    Defaults to alternating CYAN and WHITE.
    """
    if not headers:
        return

    num_cols = len(headers)
    if col_colors is None:
        col_colors = [CYAN if i % 2 == 0 else WHITE for i in range(num_cols)]

    # Calculate column widths
    col_widths = [len(str(h)) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(cell)))

    # Add padding
    col_widths = [w + 2 for w in col_widths]
    total_width = sum(col_widths) + num_cols + 1

    # Top border
    top = THIN_TL
    for i, w in enumerate(col_widths):
        top += THIN_H * w
        top += THIN_TT if i < num_cols - 1 else THIN_TR
    print(f"{BLUE}{top}{RESET}")

    # Header row
    header_line = THIN_V
    for i, h in enumerate(headers):
        header_line += f" {YELLOW}{BOLD}{str(h):^{col_widths[i] - 2}}{RESET} "
        header_line += f"{BLUE}{THIN_V}{RESET}"
    print(f"{BLUE}{header_line}")

    # Header-body separator
    sep = THIN_LT
    for i, w in enumerate(col_widths):
        sep += THIN_H * w
        sep += THIN_CROSS if i < num_cols - 1 else THIN_RT
    print(f"{BLUE}{sep}{RESET}")

    # Data rows
    for row in rows:
        line = f"{BLUE}{THIN_V}{RESET}"
        for i, cell in enumerate(row):
            color = col_colors[i] if i < len(col_colors) else WHITE
            line += f" {color}{str(cell):^{col_widths[i] - 2}}{RESET} "
            line += f"{BLUE}{THIN_V}{RESET}"
        print(line)

    # Bottom border
    bottom = THIN_BL
    for i, w in enumerate(col_widths):
        bottom += THIN_H * w
        bottom += THIN_BT if i < num_cols - 1 else THIN_BR
    print(f"{BLUE}{bottom}{RESET}")


def print_bar_chart(data, title="", max_bar_width=30):
    """Print a horizontal ASCII bar chart with colored bars.

    Args:
        data: Dictionary mapping labels (str) to numeric values.
        title: Optional title displayed above the chart.
        max_bar_width: Maximum character width of the longest bar.
    """
    if not data:
        print_warning("No data to display.")
        return

    bar_colors = [GREEN, CYAN, YELLOW, MAGENTA, BLUE, RED, WHITE]
    max_val = max(data.values()) if data.values() else 1
    max_label_len = max(len(str(k)) for k in data.keys())

    if title:
        print()
        print(f"  {BOLD}{WHITE}{title}{RESET}")
        print(f"  {GRAY}{'─' * (max_label_len + max_bar_width + 15)}{RESET}")

    for idx, (label, value) in enumerate(data.items()):
        bar_len = int((value / max_val) * max_bar_width) if max_val > 0 else 0
        color = bar_colors[idx % len(bar_colors)]
        bar = "█" * bar_len
        empty = "░" * (max_bar_width - bar_len)
        print(
            f"  {WHITE}{str(label):>{max_label_len}}{RESET} "
            f"{GRAY}│{RESET} {color}{bar}{DIM}{GRAY}{empty}{RESET} "
            f"{BOLD}{WHITE}{value}{RESET}"
        )

    print(f"  {GRAY}{' ' * max_label_len} └{'─' * (max_bar_width + 2)}{RESET}")
    print()


def print_progress_bar(current, total, label="Progress", width=30):
    """Print a progress bar (for display purposes).

    Args:
        current: Current progress value.
        total: Total/maximum value.
        label: Label displayed before the bar.
        width: Character width of the bar.
    """
    ratio = current / total if total > 0 else 0
    filled = int(ratio * width)
    bar = f"{GREEN}{'█' * filled}{GRAY}{'░' * (width - filled)}{RESET}"
    percent = ratio * 100
    print(f"  {WHITE}{label}: {bar} {BOLD}{percent:.1f}%{RESET}")


def get_valid_input(prompt, valid_options=None, allow_empty=False):
    """Prompt the user for input, optionally validating against a set of choices.

    Args:
        prompt: The prompt string shown to the user.
        valid_options: Optional list of acceptable input strings (case-insensitive).
        allow_empty: If True, accepts an empty string as valid input.

    Returns:
        The validated user input string.
    """
    while True:
        try:
            user_input = input(f"  {CYAN}▶{RESET} {prompt}").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return ""

        if not user_input and not allow_empty:
            print_error("Input cannot be empty. Please try again.")
            continue

        if valid_options:
            if user_input.upper() in [opt.upper() for opt in valid_options]:
                return user_input
            print_error(
                f"Invalid choice. Valid options: "
                f"{', '.join(valid_options)}"
            )
        else:
            return user_input


def get_int_input(prompt, min_val=None, max_val=None):
    """Prompt the user for an integer within an optional range.

    Args:
        prompt: The prompt string shown to the user.
        min_val: Optional minimum acceptable value (inclusive).
        max_val: Optional maximum acceptable value (inclusive).

    Returns:
        The validated integer, or None on interrupt.
    """
    while True:
        try:
            raw = input(f"  {CYAN}▶{RESET} {prompt}").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return None

        try:
            value = int(raw)
        except ValueError:
            print_error("Please enter a valid integer.")
            continue

        if min_val is not None and value < min_val:
            print_error(f"Value must be at least {min_val}.")
            continue
        if max_val is not None and value > max_val:
            print_error(f"Value must be at most {max_val}.")
            continue

        return value


def get_float_input(prompt, min_val=None, max_val=None):
    """Prompt the user for a float within an optional range.

    Args:
        prompt: The prompt string shown to the user.
        min_val: Optional minimum acceptable value (inclusive).
        max_val: Optional maximum acceptable value (inclusive).

    Returns:
        The validated float, or None on interrupt.
    """
    while True:
        try:
            raw = input(f"  {CYAN}▶{RESET} {prompt}").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return None

        try:
            value = float(raw)
        except ValueError:
            print_error("Please enter a valid number.")
            continue

        if min_val is not None and value < min_val:
            print_error(f"Value must be at least {min_val}.")
            continue
        if max_val is not None and value > max_val:
            print_error(f"Value must be at most {max_val}.")
            continue

        return value


def confirm(prompt="Are you sure? (y/n): "):
    """Ask for a yes/no confirmation.

    Args:
        prompt: The confirmation prompt shown to the user.

    Returns:
        True if the user confirms, False otherwise.
    """
    response = get_valid_input(prompt, valid_options=["y", "n", "yes", "no"])
    return response.lower() in ("y", "yes")


def print_welcome_banner():
    """Print a stunning ASCII-art welcome banner for the application."""
    banner = f"""
{CYAN}{BOLD}
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║   {YELLOW}  ██████╗ ██████╗  █████╗ ██████╗ ███████╗                {CYAN}║
    ║   {YELLOW} ██╔════╝ ██╔══██╗██╔══██╗██╔══██╗██╔════╝                {CYAN}║
    ║   {YELLOW} ██║  ███╗██████╔╝███████║██║  ██║█████╗                  {CYAN}║
    ║   {YELLOW} ██║   ██║██╔══██╗██╔══██║██║  ██║██╔══╝                  {CYAN}║
    ║   {YELLOW} ╚██████╔╝██║  ██║██║  ██║██████╔╝███████╗                {CYAN}║
    ║   {YELLOW}  ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═════╝ ╚══════╝                {CYAN}║
    ║                                                              ║
    ║   {GREEN} ████████╗██████╗  █████╗  ██████╗██╗  ██╗███████╗██████╗ {CYAN}║
    ║   {GREEN} ╚══██╔══╝██╔══██╗██╔══██╗██╔════╝██║ ██╔╝██╔════╝██╔══██╗{CYAN}║
    ║   {GREEN}    ██║   ██████╔╝███████║██║     █████╔╝ █████╗  ██████╔╝{CYAN}║
    ║   {GREEN}    ██║   ██╔══██╗██╔══██║██║     ██╔═██╗ ██╔══╝  ██╔══██╗{CYAN}║
    ║   {GREEN}    ██║   ██║  ██║██║  ██║╚██████╗██║  ██╗███████╗██║  ██║{CYAN}║
    ║   {GREEN}    ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝{CYAN}║
    ║                                                              ║
    ║   {MAGENTA}╭──────────────────────────────────────────────────╮       {CYAN}║
    ║   {MAGENTA}│  {WHITE}📚  Student Grade Tracker  v1.0                {MAGENTA}│       {CYAN}║
    ║   {MAGENTA}│  {GRAY}    Designed & Developed by Dhanush Varma K   {MAGENTA}│       {CYAN}║
    ║   {MAGENTA}│  {GRAY}    OOP · File I/O · Analytics · Reports      {MAGENTA}│       {CYAN}║
    ║   {MAGENTA}╰──────────────────────────────────────────────────╯       {CYAN}║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
{RESET}"""
    print(banner)


def print_menu(options):
    """Print a stylized menu from a list of (key, label) tuples.

    Args:
        options: List of (key, label) tuples representing menu choices.
    """
    print()
    max_label = max(len(label) for _, label in options)
    width = max_label + 12

    print(f"  {CYAN}{THIN_TL}{THIN_H * width}{THIN_TR}{RESET}")

    for key, label in options:
        if key == "0":
            # Special styling for the exit option
            print(f"  {CYAN}{THIN_V}{RESET}  {RED}{BOLD}[{key}]{RESET}  {GRAY}{label:<{max_label}}{RESET}  {CYAN}{THIN_V}{RESET}")
        else:
            print(f"  {CYAN}{THIN_V}{RESET}  {GREEN}{BOLD}[{key}]{RESET}  {WHITE}{label:<{max_label}}{RESET}  {CYAN}{THIN_V}{RESET}")

    print(f"  {CYAN}{THIN_BL}{THIN_H * width}{THIN_BR}{RESET}")
    print()


def format_cgpa_color(cgpa):
    """Return the CGPA string with color coding based on performance level.

    Args:
        cgpa: The CGPA value (float).

    Returns:
        A color-coded string representation of the CGPA.
    """
    if cgpa >= 8.5:
        return f"{GREEN}{BOLD}{cgpa:.2f}{RESET}"
    elif cgpa >= 7.0:
        return f"{CYAN}{cgpa:.2f}{RESET}"
    elif cgpa >= 6.0:
        return f"{YELLOW}{cgpa:.2f}{RESET}"
    elif cgpa >= 5.0:
        return f"{MAGENTA}{cgpa:.2f}{RESET}"
    else:
        return f"{RED}{BOLD}{cgpa:.2f}{RESET}"


def format_grade_color(grade):
    """Return the grade string with color coding.

    Args:
        grade: The grade string (e.g. 'O', 'A+', 'F').

    Returns:
        A color-coded string representation of the grade.
    """
    grade_colors = {
        "O": GREEN + BOLD,
        "A+": GREEN,
        "A": CYAN,
        "B+": BLUE,
        "B": YELLOW,
        "C": MAGENTA,
        "D": RED,
        "F": RED + BOLD,
    }
    color = grade_colors.get(grade.upper(), WHITE)
    return f"{color}{grade}{RESET}"


def print_key_value(key, value, key_width=20):
    """Print a key-value pair with consistent formatting.

    Args:
        key: The label/key string.
        value: The value to display.
        key_width: Fixed width for the key column.
    """
    print(f"  {GRAY}{str(key):>{key_width}}{RESET}  {CYAN}:{RESET}  {WHITE}{value}{RESET}")


def print_divider(style="thin", width=60):
    """Print a decorative divider line.

    Args:
        style: 'thin' for single-line, 'thick' for double-line, 'dotted' for dots.
        width: Character width of the divider.
    """
    styles = {
        "thin": f"{GRAY}{THIN_H * width}{RESET}",
        "thick": f"{CYAN}{BOX_H * width}{RESET}",
        "dotted": f"{GRAY}{'· ' * (width // 2)}{RESET}",
    }
    print(f"  {styles.get(style, styles['thin'])}")
