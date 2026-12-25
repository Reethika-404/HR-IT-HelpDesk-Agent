
from langgraph.graph import StateGraph, START, END

from app.agent.state import WorkMateState
from app.agent.nodes import (
    classify_question,
    retrieve_policy,
    retrieve_employee_data,
    generate_response,
    check_guardrails
)


def route_question(state: WorkMateState):
    if state["intent"] == "employee_data":
        return "retrieve_employee_data"

    return "retrieve_policy"


# Create the graph
def route_after_guardrails(state: WorkMateState):
    if state["intent"] in ["blocked", "out_of_scope"]:
        return "end"

    return "classify"
builder = StateGraph(WorkMateState)

# Register nodes
builder.add_node("classify", classify_question)
builder.add_node("retrieve_policy", retrieve_policy)
builder.add_node("retrieve_employee_data", retrieve_employee_data)
builder.add_node("generate_response", generate_response)
builder.add_node("check_guardrails", check_guardrails)
# Define workflow

builder.add_edge(START, "check_guardrails")
builder.add_conditional_edges(
    "check_guardrails",
    route_after_guardrails,
    {
        "end": END,
        "classify": "classify"
    }
)
#builder.add_edge(START, "classify")

builder.add_conditional_edges(
    "classify",
    route_question,
    {
        "retrieve_policy": "retrieve_policy",
        "retrieve_employee_data": "retrieve_employee_data"
    }
)

def route_after_policy(state: WorkMateState):
    if state.get("intent") == "no_relevant_policy":
        return "end"

    return "generate_response"
builder.add_conditional_edges(
    "retrieve_policy",
    route_after_policy,
    {
        "end": END,
        "generate_response": "generate_response"
    }
)
builder.add_edge("retrieve_employee_data", "generate_response")
builder.add_edge("generate_response", END)

# Compile the graph
workmate_graph = builder.compile()
