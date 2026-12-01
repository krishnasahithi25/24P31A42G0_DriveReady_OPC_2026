import logging
from typing import Optional
from pydantic import BaseModel, Field
from langchain.agents import create_agent
from langgraph.types import interrupt
from tools import llm, get_destination_info, get_budget_tips, search_faq, save_trip

log = logging.getLogger("team")


class TripPlan(BaseModel):
    name: str = Field(description="Traveler's first name")
    destination: str = Field(description="Destination city or place")
    dates: str = Field(description="Travel dates as the user said them")
    budget: str = Field(description="User's budget or budget tier, e.g. 'budget' or 'Rs 15,000'")
    travelers: int = Field(description="Number of travelers", ge=1)


class TripCheck(BaseModel):
    complete: bool = Field(
        description="True only if name, destination, travel dates, budget and number of travelers are ALL given"
    )
    trip: Optional[TripPlan] = Field(default=None, description="Fill only when complete is true")


ADVISOR_PROMPT = """You are the assistant for SmartTrip Travel Planner.

Facts:
- We help users plan trips.
- We suggest tourist attractions, activities and travel tips.
- We provide budget-friendly travel suggestions.
- Users should share their destination and travel dates.

Rules:
- Use get_destination_info, get_budget_tips and search_faq; never guess.
- Never invent flight or hotel prices.
- Never guarantee weather conditions.
- If information is unavailable, clearly say so.
- Consider the user's budget when suggesting trips.
- If the user wants to finalize a trip plan, make sure you have name, destination, travel dates, budget and number of travelers; ask for anything missing.
- When all trip details are complete, tell them the owner will review and confirm the plan.

Format:
- Reply politely in under 60 words.
- Use simple English.
- Give suggestions in bullet points when needed."""

CHECKER_PROMPT = (
    "You are a data extractor. Extract trip details from the message into TripCheck. "
    "Set complete=True only if name, destination, dates, budget, and travelers are ALL given. "
    "Otherwise set complete=False and trip=None. Do not answer the user's question."
)

advisor_agent = create_agent(
    model=llm,
    tools=[get_destination_info, get_budget_tips, search_faq],
    system_prompt=ADVISOR_PROMPT,
)
checker = llm.with_structured_output(TripCheck)


def travel_advisor(state: dict) -> dict:
    result = advisor_agent.invoke({"messages": [{"role": "user", "content": state["message"]}]})
    update = {
        "reply": result["messages"][-1].content,
        "done": state.get("done", []) + ["travel_advisor"],
    }
    try:
        check = checker.invoke([("system", CHECKER_PROMPT), ("human", state["message"])])
        if check.complete and check.trip:
            update["trip"] = check.trip.model_dump()
    except Exception as e:
        log.warning("travel_advisor: TripCheck skipped (%s)", e)
    log.info("travel_advisor: trip=%s", update.get("trip"))
    return update


def marketing(state: dict) -> dict:
    post = llm.invoke(
        [
            (
                "system",
                "You write short, polite travel posts for SmartTrip Travel Planner. "
                "Use simple English, under 40 words. Never invent flight or hotel prices "
                "or guarantee weather conditions.",
            ),
            ("human", state["message"]),
        ]
    ).content
    log.info("marketing: draft post written")
    return {
        "post": post,
        "reply": "Draft post for you to review:\n" + post,
        "done": state.get("done", []) + ["marketing"],
    }


def owner_approval(state: dict) -> dict:
    decision = interrupt({"question": "Approve this trip plan?", "trip": state["trip"]})
    approved = str(decision).strip().lower() in ("yes", "y")
    log.info("owner_approval: approved=%s", approved)
    return {"approved": approved}


def operations(state: dict) -> dict:
    t = state["trip"]
    save_trip(t)
    itinerary = (
        f"TRIP CONFIRMATION · SmartTrip Travel Planner\n"
        f"Traveler: {t['name']} ({t['travelers']} traveler(s))\n"
        f"Destination: {t['destination'].title()} · Dates: {t['dates']}\n"
        f"Budget: {t['budget']} (Note: live flight/hotel prices & weather are not included)"
    )
    log.info("operations: saved trip for %s to %s", t["name"], t["destination"])
    return {
        "itinerary": itinerary,
        "reply": f"Confirmed, {t['name']}!\n{itinerary}",
        "done": state.get("done", []) + ["operations"],
    }


def decline(state: dict) -> dict:
    log.info("decline: owner said no")
    return {
        "reply": "Sorry, we cannot confirm this trip plan right now. Our team will contact you shortly."
    }