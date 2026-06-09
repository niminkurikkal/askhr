# mcp_tools.py - MCP Tool that fetches live leave balance for a logged-in employee

def get_leave_balance(employee_data):
    """
    MCP Tool: Given an employee's data, return their leave balance as a readable string.
    This simulates fetching live data from an HR database.
    """
    name = employee_data["name"]
    leaves = employee_data["leaves"]

    balance_lines = [f"Leave balance for {name}:\n"]

    for leave_type, values in leaves.items():
        total = values["total"]
        used = values["used"]
        remaining = total - used
        balance_lines.append(
            f"  {leave_type.capitalize()} Leave: {remaining} remaining out of {total} (used: {used})"
        )

    return "\n".join(balance_lines)


# Define it as an MCP-style tool descriptor (this is what Claude sees)
LEAVE_BALANCE_TOOL = {
    "name": "get_leave_balance",
    "description": "Fetches the current leave balance for the logged-in employee. Use this when the employee asks how many leaves they have left, or how many they have used.",
    "input_schema": {
        "type": "object",
        "properties": {
            "employee_id": {
                "type": "string",
                "description": "The employee ID of the logged-in user"
            }
        },
        "required": ["employee_id"]
    }
}


# Test it when run directly
if __name__ == "__main__":
    # Simulate a logged-in employee
    test_employee = {
        "name": "Arjun Menon",
        "leaves": {
            "casual": {"total": 12, "used": 4},
            "sick": {"total": 8, "used": 1},
            "earned": {"total": 15, "used": 5},
        }
    }

    result = get_leave_balance(test_employee)
    print(result)