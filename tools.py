
import csv
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()  # Reads GROQ_API_KEY from .env

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.2,
    max_retries=3
)

def save_trip(trip: dict, path: str = "data/trips.csv") -> None:
    """Append one approved travel plan to the trips file."""

    os.makedirs("data", exist_ok=True)

    is_new = not os.path.exists(path)

    fieldnames = [
        "name",
        "destination",
        "date",
        "budget",
        "travelers"
    ]

    with open(path, "a", newline="", encoding="utf-8") as f:

        writer = csv.DictWriter(
            f,
            fieldnames=fieldnames
        )

        if is_new:
            writer.writeheader()

        writer.writerow({
            field: trip.get(field, "")
            for field in fieldnames
        })
