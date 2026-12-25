
from mcp.server.fastmcp import FastMCP

from app.database.employee_repository import get_employee_leave_balance

# Create the MCP server
mcp = FastMCP("WorkMate Employee Tools")


@mcp.tool()
def get_leave_balance(employee_id: str) -> dict:
    """
    Retrieve an employee's annual and sick leave balances
    using their employee ID.
    """

    employee = get_employee_leave_balance(employee_id)

    if employee is None:
        return {
            "found": False,
            "message": "Employee not found."
        }

    return {
        "found": True,
        "employee_id": employee[0],
        "employee_name": employee[1],
        "annual_leave_balance": employee[2],
        "sick_leave_balance": employee[3]
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")
