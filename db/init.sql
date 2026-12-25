
CREATE TABLE IF NOT EXISTS employees (
    employee_id VARCHAR(20) PRIMARY KEY,
    employee_name VARCHAR(100) NOT NULL,
    department VARCHAR(100),
    annual_leave_balance INTEGER NOT NULL DEFAULT 0,
    sick_leave_balance INTEGER NOT NULL DEFAULT 0
);

INSERT INTO employees (
    employee_id,
    employee_name,
    department,
    annual_leave_balance,
    sick_leave_balance
)
VALUES
    ('E101', 'Alice Johnson', 'Engineering', 12, 7),
    ('E102', 'David Smith', 'Human Resources', 8, 5),
    ('E103', 'Maya Patel', 'IT', 15, 9)
ON CONFLICT (employee_id) DO NOTHING;
