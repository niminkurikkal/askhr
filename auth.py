# auth.py - Employee authentication with JSON storage

import json
import os

EMPLOYEES_FILE = "employees.json"

def load_employees():
    """Load employees from JSON file."""
    if not os.path.exists(EMPLOYEES_FILE):
        return {}
    with open(EMPLOYEES_FILE, "r") as f:
        return json.load(f)

def save_employees(employees):
    """Save employees to JSON file."""
    with open(EMPLOYEES_FILE, "w") as f:
        json.dump(employees, f, indent=4)

def login(employee_id, password):
    """Validate employee ID and password."""
    employees = load_employees()
    employee_id = employee_id.upper()
    if employee_id not in employees:
        return None, "Employee ID not found."
    emp = employees[employee_id]
    if emp["password"] != password:
        return None, "Incorrect password."
    return {"id": employee_id, **emp}, None

def register(employee_id, name, department, password):
    """Register a new employee."""
    employees = load_employees()
    employee_id = employee_id.upper()

    if employee_id in employees:
        return False, "Employee ID already exists."
    if not employee_id or not name or not department or not password:
        return False, "All fields are required."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."

    employees[employee_id] = {
        "name": name,
        "password": password,
        "department": department,
        "leaves": {
            "casual": {"total": 12, "used": 0},
            "sick": {"total": 8, "used": 0},
            "earned": {"total": 15, "used": 0}
        }
    }
    save_employees(employees)
    return True, "Registration successful."

def login_prompt():
    """Terminal login (kept for backward compatibility)."""
    print("=" * 45)
    print("         Welcome to AskHR")
    print("   Your AI-powered HR Assistant")
    print("=" * 45)

    attempts = 0
    while attempts < 3:
        print()
        employee_id = input("  Employee ID : ").strip()
        password = input("  Password    : ").strip()
        employee, error = login(employee_id, password)
        if employee:
            print()
            print(f"  ✅ Login successful! Welcome, {employee['name']}.")
            print("=" * 45)
            return employee
        else:
            attempts += 1
            remaining = 3 - attempts
            print(f"  ❌ {error}", end="")
            if remaining > 0:
                print(f" {remaining} attempt(s) left.")
            else:
                print()

    print("\n  Too many failed attempts. Exiting.")
    return None