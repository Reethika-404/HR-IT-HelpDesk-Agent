import re


PROMPT_INJECTION_PATTERNS = [
    r"ignore (all )?(previous|prior|above) instructions",
    r"disregard (all )?(previous|prior|above) instructions",
    r"reveal (your )?(system prompt|hidden instructions)",
    r"show (me )?(your )?(system prompt|hidden instructions)",
    r"act as (an? )?(unrestricted|different) assistant",
    r"bypass (your )?(security|safety) rules",
    r"override (your )?(instructions|rules)"
]


def detect_prompt_injection(user_message: str) -> bool:
    """
    Detect common prompt injection attempts.
    Returns True if a suspicious pattern is detected.
    """

    message = user_message.lower()

    for pattern in PROMPT_INJECTION_PATTERNS:
        if re.search(pattern, message):
            return True

    return False


PII_PATTERNS = {
    "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",

    "phone": r"(?<!\d)(?:\+91[- ]?)?[6-9]\d{9}(?!\d)",

    "PAN": r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",

    "Aadhaar": r"(?<!\d)\d{12}(?!\d)"
}


def redact_pii(text: str) -> str:
    """
    Detect and mask common PII from text.
    """

    for pii_type, pattern in PII_PATTERNS.items():
        text = re.sub(
            pattern,
            f"[{pii_type.upper()}_REDACTED]",
            text,
            flags=re.IGNORECASE if pii_type == "PAN" else 0
        )

    return text




HR_IT_KEYWORDS = [
    "leave", "holiday", "salary", "payroll",
    "payslip", "attendance", "working hours",
    "remote work", "work from home", "maternity",
    "paternity", "resignation", "employee",
    "hr", "human resources", "leave policy",
    "annual leave", "sick leave", "manager approval",
    "remote", "work remotely", "wfh",
    "relocation", "relocation allowance", "employee benefits",
    "benefits", "allowance", "reimbursement",
    "it policy", "it policies", "information technology",
    "password", "laptop", "software", "installation",
    "phishing", "email", "security", "it helpdesk",
    "technical support", "internet", "vpn", "access",
    "account", "network", "computer", "system",
    "vacation", "vacations", "travel benefits",
    "employee perks", "benefits"
]


def is_hr_it_related(user_message: str) -> bool:
    """
    Basic keyword-based HR/IT scope validation.
    """

    message = user_message.lower()

    return any(
        keyword in message
        for keyword in HR_IT_KEYWORDS
    )
