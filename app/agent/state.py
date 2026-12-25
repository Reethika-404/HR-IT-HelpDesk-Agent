
from typing import TypedDict, Optional, Any


class WorkMateState(TypedDict):
    user_question: str
    intent: Optional[str]
    policy_context: Optional[str]
    employee_data: Optional[dict[str, Any]]
    response: Optional[str]
    authenticated_employee_id: Optional[str]
    sources: Optional[list[str]]
