import csv
import logging
import os
import re
import smtplib
from email.message import EmailMessage

import gspread
from dotenv import load_dotenv
from langchain.tools import tool
from langchain_groq import ChatGroq

load_dotenv()

log = logging.getLogger("team")

llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0.2, max_retries=3)

# Per-day or per-package base estimates (INR) for budget guidance
PACKAGE_RATES = {
    "goa": 4500,
    "manali": 4000,
    "jaipur": 3500,
    "kerala": 5000,
    "ooty": 3800,
    "vizag": 3000,
}

HOURS = {
    "monday": "9 am to 8 pm",
    "tuesday": "9 am to 8 pm",
    "wednesday": "9 am to 8 pm",
    "thursday": "9 am to 8 pm",
    "friday": "9 am to 8 pm",
    "saturday": "9 am to 8 pm",
    "sunday": "10 am to 6 pm",
}

FAQS = {
    "planning": "We help users plan trips with tourist attractions, activities, and budget-friendly suggestions.",
    "requirements": "Users should share their destination, travel dates, number of travelers, and budget for better recommendations.",
    "pricing": "We never invent flight or hotel prices; we share general budget-friendly guidance and estimates.",
    "weather": "We never guarantee weather conditions; seasonal tips are only general guidance.",
    "unavailable": "If specific information is unavailable, we clearly say so instead of guessing.",
    "budget": "We always consider the user's budget when suggesting destinations, stays, and activities.",
    "booking": "Trip requests are reviewed and confirmed by our travel team before final booking.",
    "cancellation": "Cancellation terms depend on the hotel, transport, or activity provider and are shared before confirmation.",
    "support": "Support hours are Monday to Saturday 9 am to 8 pm, and Sunday 10 am to 6 pm.",
    "group_trips": "Solo, couple, family, and group trips are supported with budget-aware options.",
    "itinerary": "We suggest key attractions, local activities, and practical travel tips tailored to your trip.",
    "transparency": "All estimated totals are shared clearly before final confirmation.",
}

gc = gspread.service_account(filename="credentials.json")
sheet = gc.open_by_key(os.environ["SHEET_ID"]).sheet1


@tool
def get_estimate(destination: str, travelers: int = 1, days: int = 1) -> str:
    """Get a rough budget estimate in rupees for a destination, travelers, and days.

    Args:
        destination: Destination name, e.g. "goa", "manali", "jaipur", "kerala", "ooty", or "vizag"
        travelers: Number of travelers
        days: Number of days
    """
    key = destination.lower().strip()
    rate = PACKAGE_RATES.get(key)
    if rate is None:
        return (
            f"Exact rate for '{destination}' is not in our quick list "
            f"({', '.join(PACKAGE_RATES)}). Please share your budget so we can suggest options."
        )
    est = rate * max(1, travelers) * max(1, days)
    return f"Rough guide estimate for {travelers} traveler(s) x {days} day(s) in {destination}: ~Rs {est}"


@tool
def is_open(day: str) -> str:
    """Check SmartTrip Travel Planner support hours for a day of the week, e.g. "sunday"."""
    hours = HOURS.get(day.lower().strip())
    return f"Open {hours} on {day}." if hours else f"'{day}' is not a day of the week."


@tool
def search_faq(question: str) -> str:
    """Search SmartTrip Travel Planner policies and FAQs: planning, budget guidance,
    weather disclaimers, pricing rules, booking confirmation, and support hours."""
    tokens = set(re.findall(r"[a-z0-9_]+", question.lower()))
    scored = []
    for key, text in FAQS.items():
        doc_tokens = set(re.findall(r"[a-z0-9_]+", f"{key} {text}".lower()))
        score = len(tokens & doc_tokens)
        scored.append((score, text))
    scored.sort(key=lambda x: x[0], reverse=True)
    top_docs = [doc for score, doc in scored[:3] if score > 0]
    if not top_docs:
        top_docs = list(FAQS.values())[:3]
    return "\n".join(top_docs)


def save_order_csv(order: dict, path: str = "data/trip_plans.csv") -> None:
    """Append one trip request to the CSV backup file."""
    os.makedirs("data", exist_ok=True)
    is_new = not os.path.exists(path)
    fieldnames = ["name", "destination", "dates", "travelers", "budget", "total"]
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if is_new:
            writer.writeheader()
        writer.writerow({k: order.get(k, "") for k in fieldnames})


def save_order(order: dict) -> None:
    """Append one trip request to Google Sheets (fallback to CSV if Sheets fails)."""
    row = [
        order["name"],
        order["destination"],
        order["dates"],
        order["travelers"],
        order["budget"],
        order["total"],
    ]
    try:
        sheet.append_row(row)
        log.info("sheets: row added for %s", order["name"])
    except Exception:
        log.exception("Sheets failed; saved to CSV instead")
        save_order_csv(order)


def send_email(to: str, subject: str, body: str) -> None:
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = os.environ["GMAIL_ADDRESS"], to, subject
    msg.set_content(body)
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(os.environ["GMAIL_ADDRESS"], os.environ["GMAIL_APP_PASSWORD"])
            server.send_message(msg)
        log.info("gmail: sent '%s'", subject)
    except Exception:
        log.exception("Email failed")