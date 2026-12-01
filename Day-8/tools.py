import csv
import os
import chromadb
from dotenv import load_dotenv
from langchain.tools import tool
from langchain_groq import ChatGroq

load_dotenv()  # reads GROQ_API_KEY from .env
llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0.2, max_retries=3)

DESTINATIONS = {
    "goa": {
        "attractions": "Baga Beach, Fort Aguada, Old Goa Churches, Dudhsagar Falls",
        "activities": "beach walks, sunset cruise, local spice farm visit, street food tour",
        "tips": "Use local buses or rent a scooter to save money; visit South Goa for quieter beaches.",
    },
    "jaipur": {
        "attractions": "Amber Fort, Hawa Mahal, City Palace, Jantar Mantar",
        "activities": "heritage walk, local bazaar shopping, traditional Rajasthani thali dinner",
        "tips": "Buy a composite monument ticket to save on entry fees; use the metro or shared autos.",
    },
    "manali": {
        "attractions": "Hadimba Temple, Solang Valley, Old Manali, Jogini Waterfall",
        "activities": "short nature treks, riverside cafe hopping, local market stroll",
        "tips": "Stay in Old Manali for budget hostels; travel by overnight state bus to save costs.",
    },
    "munnar": {
        "attractions": "Tea Museum, Eravikulam National Park, Mattupetty Dam, Top Station",
        "activities": "tea plantation walk, viewpoint sunrise, spice garden tour",
        "tips": "Book shared jeeps for sightseeing; carry a light jacket for cool evenings.",
    },
    "pondicherry": {
        "attractions": "Promenade Beach, White Town, Auroville, Paradise Beach",
        "activities": "cycling in White Town, cafe hopping, sunrise walk by the sea",
        "tips": "Rent a bicycle or scooter; many beachside spots and heritage streets are free to explore.",
    },
}

BUDGET_TIPS = {
    "budget": "Stay in hostels or homestays, use public buses or trains, and eat at local eateries.",
    "mid-range": "Choose 3-star guesthouses, mix local transport with cabs, and book attractions early.",
    "comfort": "Pick boutique stays near main sights, hire a private cab for day trips, and pre-book tours.",
}

TRAVEL_FAQS = {
    "prices": "We never invent or quote live flight or hotel prices. Please check airline or hotel websites for live rates.",
    "weather": "We never guarantee weather conditions. Please check a live weather forecast close to your travel dates.",
    "required_info": "To plan a trip, please share your destination, travel dates, budget, and number of travelers.",
    "budget_options": "We focus on budget-friendly travel suggestions like public transport, homestays, and free local sights.",
    "local_transport": "Buses, metro trains, and rented scooters or bicycles are usually the most affordable ways to get around.",
    "advance_booking": "Booking trains, buses, and stays 2 to 4 weeks early helps keep costs lower.",
    "packing": "Carry light layers, comfortable walking shoes, a refillable water bottle, and basic medicines.",
    "safety": "Keep digital copies of your ID, share your itinerary with family, and use verified transport.",
    "unavailable": "If destination or live fare details are unavailable in our guide, we clearly tell you instead of guessing.",
    "food": "Try local street food or small family-run restaurants for authentic meals at lower prices.",
}

client = chromadb.PersistentClient(path="data/chroma")
faq = client.get_or_create_collection(name="smarttrip_faq")
faq.upsert(ids=list(TRAVEL_FAQS.keys()), documents=list(TRAVEL_FAQS.values()))


def save_trip(trip: dict, path: str = "data/trips.csv") -> None:
    """Append one approved trip plan to the trips CSV file."""
    os.makedirs("data", exist_ok=True)
    is_new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["name", "destination", "dates", "budget", "travelers"]
        )
        if is_new:
            writer.writeheader()
        writer.writerow(trip)


@tool
def get_destination_info(destination: str) -> str:
    """Get tourist attractions, activities, and travel tips for a destination.

    Args:
        destination: City or place name, e.g. "Goa", "Jaipur", "Manali", "Munnar", or "Pondicherry"
    """
    info = DESTINATIONS.get(destination.lower().strip())
    if info is None:
        return (
            f"Details for '{destination}' are unavailable in our guide. "
            f"Available destinations: {', '.join(d.title() for d in DESTINATIONS)}."
        )
    return (
        f"Destination: {destination.title()}\n"
        f"Attractions: {info['attractions']}\n"
        f"Activities: {info['activities']}\n"
        f"Tips: {info['tips']}"
    )


@tool
def get_budget_tips(budget_level: str) -> str:
    """Get budget-friendly travel tips for a budget level: 'budget', 'mid-range', or 'comfort'."""
    tips = BUDGET_TIPS.get(budget_level.lower().strip())
    if tips is None:
        return (
            f"Tips for '{budget_level}' are unavailable. "
            f"Choose from: {', '.join(BUDGET_TIPS)}."
        )
    return f"{budget_level.title()} travel tips: {tips}"


@tool
def search_faq(question: str) -> str:
    """Search SmartTrip Travel Planner FAQs for policies on flight/hotel prices,
    weather disclaimers, packing, local transport, safety, and booking tips.
    """
    results = faq.query(query_texts=[question], n_results=3)
    return "\n".join(results["documents"][0])  