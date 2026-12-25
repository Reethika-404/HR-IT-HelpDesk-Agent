
from app.database.connection import get_db_connection

def get_employee_leave_balance(employee_id):
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT employee_id, employee_name,
                       annual_leave_balance, sick_leave_balance
                FROM employees
                WHERE employee_id = %s
                """,
                (employee_id,)
            )

            employee = cursor.fetchone()
            return employee

    finally:
        connection.close()
