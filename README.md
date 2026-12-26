# Employee-Attendance-Workforce-Analytics
A Python-based employee attendance management and workforce analytics system using SQLite, Pandas, NumPy, and Matplotlib.
Employee Attendance & Workforce Analytics System

1. Project Overview

The Employee Attendance & Workforce Analytics System is a Python-based application designed to manage employee attendance, department information, and leave records.

The system helps HR administrators maintain attendance records, generate monthly attendance reports, analyze department-wise attendance, and export reports in CSV format.

2. Objectives

Manage employee and department information.

Record daily employee attendance.

Maintain employee leave records.

Generate monthly attendance reports.

Analyze department-wise attendance.

Export attendance reports into CSV files.

Visualize attendance data using charts.

3. Technologies Used

Technology

Purpose

Python

Application development

SQLite

Database management

NumPy

Numerical operations

Pandas

Data processing and analysis

Matplotlib

Data visualization

CSV

Report exporting

4. Main Modules

Add Department

View Departments

Add Employee

View Employees

Mark Daily Attendance

Record Leave

Monthly Employee Attendance Report

Department-wise Attendance Analysis

Export Attendance Register to CSV

Department Attendance Chart

Leave Management Report

5. Database Design

The project uses SQLite with four main tables:

Departments: Stores department information.

Employees: Stores employee details and department IDs.

Attendance: Stores daily attendance status.

Leave_Records: Stores leave dates, leave types, and approval status.

6. Attendance Calculation

Attendance Percentage is calculated using:

Attendance Percentage = (Present Days / (Present Days + Absent Days)) × 100

Approved leave is recorded separately as Leave and excluded from the percentage calculation.

7. Project Output

The application generates:

Monthly attendance report.

Department-wise attendance analysis.

Attendance register CSV file.

Leave management report.

Department attendance bar chart.

8. How to Run the Project

Step 1: Install Python

Install Python 3 on your computer.

Step 2: Install Required Libraries

pip install -r requirements.txt

Step 3: Run the Application

python main.py

The SQLite database is created automatically when the application starts.

9. Project Structure

Employee_Attendance_Workforce_Analytics/
│
├── main.py
├── requirements.txt
├── README.md
├── attendance.db
├── attendance_register.csv
├── monthly_attendance_2026-12.csv
├── leave_report.csv
└── department_attendance.png

Generated database, reports, and chart files appear after running the application.

10. Future Enhancements

Web-based HR dashboard.

Employee login and authentication.

Automated leave approval workflow.

Date-wise attendance visualization.

Advanced workforce analytics.

11. Conclusion

The Employee Attendance & Workforce Analytics System simplifies employee attendance management and improves the process of generating HR reports. It demonstrates the practical use of Python, SQLite, Pandas, NumPy, and Matplotlib in a real-world workforce management application.
