import logging
import os
from typing import Optional

from langchain.agents import create_agent
from langgraph.types import interrupt
from pydantic import BaseModel, Field

from tools import PACKAGE_RATES, get_estimate, is_open, llm, save_order, search_faq, send_email

log = logging.getLogger("team")


class TripRequest(BaseModel):
    name: str = Field(description="Traveler's first name")
    destination: str = Field(description="Trip destination")
    dates: str = Field(description="Travel dates as given by the user")
    travelers: int = Field(description="Number of travelers", ge=1)
    budget: int = Field(description="User's budget in rupees", ge=0)


class TripCheck(BaseModel):
    complete: bool = Field(
        description="True only if name, destination, dates, travelers, and budget are ALL given"
    )
    order: Optional[TripRequest] = Field(
        default=None, description="Fill only when complete is true"
    )


SALES_PROMPT = """You are the assistant for SmartTrip Travel Planner.

Facts:
- We help users plan trips.
- We suggest tourist attractions, activities and travel tips.
- We provide budget-friendly travel suggestions.
- Users should share their destination and travel dates.

Rules:
- Never invent flight or hotel prices.
- Never guarantee weather conditions.
- If information is unavailable, clearly say so.
- Consider the user's budget when suggesting trips.

Format:
- Reply politely in under 60 words.
- Use simple English.
- Give suggestions in bullet points when needed.

Use get_estimate, is_open and search_faq when helpful; never guess prices or weather.
When a trip request has name, destination, dates, travelers, and budget, share the summary and say the owner will confirm it."""

sales_agent = create_agent(
    model=llm,
    tools=[get_estimate, is_open, search_faq],
    system_prompt=SALES_PROMPT,
)
checker = llm.with_structured_output(TripCheck)


def sales(state: dict) -> dict:
    result = sales_agent.invoke({"messages": [{"role": "user", "content": state["message"]}]})
    update = {
        "reply": result["messages"][-1].content,
        "done": state.get("done", []) + ["sales"],
    }
    check = checker.invoke(state["message"])
    if check.complete and check.order:
        o = check.order.model_dump()
        dest_key = o["destination"].lower().strip()
        base_rate = PACKAGE_RATES.get(dest_key)
        o["total"] = (base_rate * o["travelers"]) if base_rate and o["budget"] == 0 else o["budget"]
        update["order"] = o
    log.info("sales: order=%s", update.get("order"))
    return update


def marketing(state: dict) -> dict:
    post = llm.invoke(
        [
            (
                "system",
                "You write short, warm travel promotion posts for SmartTrip Travel Planner. "
                "Under 40 words. Never invent flight or hotel prices or guarantee weather.",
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
    decision = interrupt({"question": "Approve this trip plan?", "order": state["order"]})
    approved = str(decision).strip().lower() in ("yes", "y")
    log.info("owner_approval: approved=%s", approved)
    return {"approved": approved}


def operations(state: dict) -> dict:
    o = state["order"]
    save_order(o)
    invoice = (
        f"TRIP SUMMARY · SmartTrip Travel Planner\n"
        f"{o['name']} · {o['travelers']} traveler(s) to {o['destination']}\n"
        f"Dates: {o['dates']} · Budget: Rs {o['budget']} · Total: Rs {o['total']}"
    )
    send_email(
        os.environ["OWNER_EMAIL"],
        f"SmartTrip Plan: {o['name']} · {o['destination']} (Rs {o['total']})",
        invoice,
    )
    log.info("operations: saved and invoiced Rs %s", o["total"])
    return {
        "invoice": invoice,
        "reply": f"Confirmed, {o['name']}!\n{invoice}",
        "done": state.get("done", []) + ["operations"],
    }


def decline(state: dict) -> dict:
    log.info("decline: owner said no")
    return {
        "reply": "Sorry, we can't confirm this trip plan right now. The owner will contact you shortly."
    }