
from typing import Optional
from typing_extensions import TypedDict
from pydantic import BaseModel, Field

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt

from tools import llm, save_trip


# Travel Plan Structure
class TravelPlan(BaseModel):
    """A travel plan extracted from customer's message."""

    name: Optional[str] = Field(
        default=None,
        description="Customer's name"
    )

    destination: Optional[str] = Field(
        default=None,
        description="Travel destination"
    )

    date: Optional[str] = Field(
        default=None,
        description="Travel dates as mentioned by customer"
    )

    budget: Optional[str] = Field(
        default=None,
        description="Customer's travel budget"
    )

    travelers: int = Field(
        default=1,
        description="Number of travelers"
    )


# Graph State
class TravelState(TypedDict, total=False):
    message: str
    order: dict
    approved: bool
    reply: str


# Structured Output
extractor = llm.with_structured_output(TravelPlan)


# SALES NODE: Understand customer travel requirements
def sales(state: TravelState) -> dict:

    trip = extractor.invoke(
        "Extract the travel requirements from this customer message. "
        "Do not invent missing details. "
        "Use null for missing optional fields.\n\n"
        + state["message"]
    )

    trip_data = trip.model_dump()

    missing = []

    if not trip_data["destination"]:
        missing.append("destination")

    if not trip_data["date"]:
        missing.append("travel dates")

    if not trip_data["budget"]:
        missing.append("budget")

    if missing:
        return {
            "order": trip_data,
            "reply": (
                "Please share your "
                + ", ".join(missing)
                + " so I can help plan your trip."
            )
        }

    return {"order": trip_data}


# OWNER APPROVAL NODE
def owner_approval(state: TravelState) -> dict:

    decision = interrupt({
        "question": "Approve this travel plan?",
        "order": state["order"]
    })

    return {
        "approved": str(decision).strip().lower() in ("yes", "y")
    }


# OPERATIONS NODE: Save approved travel plans
def operations(state: TravelState) -> dict:

    trip = state["order"]

    save_trip(trip)

    return {
        "reply": (
            f"Your trip to {trip['destination']} has been "
            f"approved, {trip['name'] or 'Traveler'}! "
            f"Travel dates: {trip['date']}. "
            f"Budget: {trip['budget']}. "
            "Thank you for choosing SmartTrip!"
        )
    }


# DECLINE NODE
def decline(state: TravelState) -> dict:

    return {
        "reply": (
            "Sorry, your travel plan could not be approved. "
            "Please contact SmartTrip for further assistance."
        )
    }


# CHECK REQUIRED INFORMATION
def after_sales(state: TravelState) -> str:

    trip = state["order"]

    if not trip.get("destination") or not trip.get("date") or not trip.get("budget"):
        return "end"

    return "owner_approval"


# CHECK OWNER DECISION
def after_approval(state: TravelState) -> str:

    return "operations" if state["approved"] else "decline"


# BUILD LANGGRAPH
builder = StateGraph(TravelState)

builder.add_node("sales", sales)
builder.add_node("owner_approval", owner_approval)
builder.add_node("operations", operations)
builder.add_node("decline", decline)

builder.add_edge(START, "sales")

builder.add_conditional_edges(
    "sales",
    after_sales,
    {
        "end": END,
        "owner_approval": "owner_approval"
    }
)

builder.add_conditional_edges(
    "owner_approval",
    after_approval,
    {
        "operations": "operations",
        "decline": "decline"
    }
)

builder.add_edge("operations", END)
builder.add_edge("decline", END)

# COMPILE GRAPH
graph = builder.compile(
    checkpointer=InMemorySaver()
)
