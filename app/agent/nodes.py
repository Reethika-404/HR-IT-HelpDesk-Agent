import os
from dotenv import load_dotenv
from google import genai
from app.agent.prompts import WORKMATE_SYSTEM_PROMPT
import asyncio
import sys
from app.rag.retriever import retrieve_relevant_chunks
from app.security.guardrails import (
    detect_prompt_injection,
    redact_pii,
    is_hr_it_related
)

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

import re

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

def classify_question(state):
    question = state["user_question"].lower()

    # Detect explicit employee IDs: E102 or ID 102
    has_employee_id = bool(
        re.search(r"\be\d+\b", question)
        or re.search(r"\b(?:my\s+id|employee\s+id|id)\s*(?:is|:)?\s*\d+\b", question)
    )

    # Detect personal leave balance questions
    has_personal_reference = bool(
        re.search(r"\b(my|mine|me|i)\b", question)
    )

    has_balance_reference = bool(
        re.search(
            r"\b(balance|remaining|left|available)\b",
            question
        )
    )

    leave_keywords = [
        "leave",
        "annual",
        "sick"
    ]

    asks_about_leave = any(
        keyword in question
        for keyword in leave_keywords
    )

    if (
        asks_about_leave
        and (
            has_employee_id
            or (has_personal_reference and has_balance_reference)
        )
    ):
        intent = "employee_data"
    else:
        intent = "policy"

    print("Detected intent:", intent)

    return {"intent": intent}


def retrieve_policy(state):
    question = state["user_question"]

    results = retrieve_relevant_chunks(question)

    documents = results["documents"][0]
    metadata = results["metadatas"][0]
    distances = results["distances"][0]

    # Provisional cosine-distance threshold
    DISTANCE_THRESHOLD = 0.52

    # Keep only sufficiently relevant documents
    relevant_results = [
        (document, item, distance)
        for document, item, distance
        in zip(documents, metadata, distances)
        if distance < DISTANCE_THRESHOLD
    ]

    # No sufficiently relevant policy found
    if not relevant_results:
        return {
            "policy_context": "",
            "sources": [],
            "response": (
                "I couldn't find this information in the "
                "available HR/IT policies. Please contact "
                "the HR or IT Helpdesk for assistance."
            ),
            "intent": "no_relevant_policy"
        }

    policy_context = "\n\n".join(
        document
        for document, item, distance in relevant_results
    )

    sources = list(dict.fromkeys(
        item["source"]
        for document, item, distance in relevant_results
    ))

    print("DEBUG - Question:", question)
    print(
        "DEBUG - Relevant distances:",
        [distance for _, _, distance in relevant_results]
    )

    return {
        "policy_context": policy_context,
        "sources": sources
    }

async def retrieve_employee_data(state):
    question = state["user_question"]

    # Get employee ID mentioned in the question, if any
    # words = question.upper().replace("?", "").split()

    employee_match = re.search(
        r"\b(?:employee\s+id|my\s+id|id)\s*(?:is|:)?\s*(e?\d+)\b",
        question,
        re.IGNORECASE
    )

    requested_employee_id = None

    if employee_match:
        requested_employee_id = employee_match.group(1).upper()

        if requested_employee_id.isdigit():
            requested_employee_id = "E" + requested_employee_id

    # Get the authenticated employee identity
    authenticated_employee_id = state.get(
        "authenticated_employee_id"
    )

    print("DEBUG - Requested employee ID:", requested_employee_id)
    print("DEBUG - Authenticated employee ID:", authenticated_employee_id)
    if not authenticated_employee_id:
        return {
            "employee_data": {
                "found": False,
                "message": "Authentication required to access employee records."
            }
        }

    # Use authenticated identity when no ID is specified
    employee_id = requested_employee_id or authenticated_employee_id

    # Verify employee authorization
    if employee_id != authenticated_employee_id:
        return {
            "employee_data": {
                "found": False,
                "message": "You are not authorized to access this employee's records."
            }
        }

    # Call the MCP tool
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.tools.employee_mcp_server"],
        env=os.environ.copy()
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.call_tool(
                "get_leave_balance",
                {"employee_id": employee_id}
            )
            print("DEBUG - MCP result:", repr(result))
            print("DEBUG - MCP content:", repr(result.content))
            print("DEBUG - MCP structured content:", repr(
            getattr(result, "structuredContent", None)
        ))
            employee_data = {}

            for item in result.content:
                if hasattr(item, "text"):
                    import json
                    employee_data = json.loads(item.text)

            return {"employee_data": employee_data}
        

def generate_response(state):
    intent = state["intent"]

    # Handle employee-specific data directly
    if intent == "employee_data":
        employee_data = state.get("employee_data", {})

        if not employee_data.get("found"):
            answer = employee_data.get(
                "message",
                "Unable to retrieve employee information."
            )
        else:
            answer = (
                f"Employee {employee_data['employee_id']} "
                f"({employee_data['employee_name']}) has "
                f"{employee_data['annual_leave_balance']} annual leave days "
                f"and {employee_data['sick_leave_balance']} sick leave days remaining."
            )

        # Apply output PII protection
        answer = redact_pii(answer)

        return {
            "response": answer
        }

    # Handle policy questions
    context = state.get("policy_context", "")
    sources = state.get("sources") or []

    prompt = f"""
{WORKMATE_SYSTEM_PROMPT}

Use the following trusted information to answer the employee.

Information:
{context}

Employee question:
{state["user_question"]}

Instructions:
- Answer clearly and naturally.
- Use only the supplied information.
- Never invent employee details or company policies.
- If the information is unavailable, say so.
- Do not reveal confidential information.
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    answer = response.text or "I couldn't generate a response."

    # Attach source attribution
    if sources:
        answer += "\n\nSources: " + ", ".join(sources)

    # Apply output PII protection
    answer = redact_pii(answer)

    return {
        "response": answer,
        "sources": sources
    }

def check_guardrails(state):
    user_question = state["user_question"]

    # Check for prompt injection
    if detect_prompt_injection(user_question):
        return {
            "intent": "blocked",
            "response": (
                "Your request was blocked because it contains "
                "instructions that violate security rules."
            )
        }

    # Redact sensitive information
    safe_question = redact_pii(user_question)

    # Check whether the question is HR/IT related
    if not is_hr_it_related(safe_question):
        return {
            "intent": "out_of_scope",
            "response": (
                "I'm WorkMate AI, an HR and IT Helpdesk Assistant. "
                "I can only help with HR and IT-related questions."
            )
        }

    return {
        "user_question": safe_question,
        "intent": None
    }