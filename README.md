# Employee Attendance & Workforce Analytics System

## Requirements
- Python 3.10 or newer
- VS Code or another Python editor

## Setup
1. Open this project folder in VS Code.
2. Open Terminal in VS Code.
3. Install the libraries:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Run the application:

   ```bash
   python main.py
   ```

The SQLite database (`attendance.db`) is created automatically the first time the application runs.

## Date format
Enter dates as `YYYY-MM-DD`, for example `2026-12-25`.
Enter report months as `YYYY-MM`, for example `2026-12`.

## Attendance percentage rule
Attendance percentage = Present / (Present + Absent) * 100.
Leave records are excluded from this denominator. This starter version summarizes dates with recorded attendance; it does not yet create automatic attendance rows for weekends, holidays, or missing days.

## Files generated
- `attendance_register.csv` — complete attendance register
- `monthly_attendance_YYYY-MM.csv` — monthly employee summary
- `department_attendance.png` — department chart

## Suggested demo sequence
1. View the default departments.
2. Add two or three employees.
3. Mark attendance on a few dates.
4. Generate a monthly report.
5. View department-wise analysis and export CSV.

 ## 📸 Screenshots

### 1. Main Menu
![Main Menu](main_menu.jpg)

### 2. Attendance Registration
![Attendance Registration](attendence_registration.jpg)

### 3. Monthly Attendance Report
![Monthly Attendance](monthly_attendence.jpg)

### 4. Department-wise Attendance Analysis
![Department Attendance](department_attendence.jpg)

### 5. Leave Management Report
![Leave Report](leave_report.jpg)
 
