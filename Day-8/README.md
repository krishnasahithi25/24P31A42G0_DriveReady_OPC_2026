SmartTrip Travel Planner - Day 8

This is my Day 8 multi-agent project for SmartTrip Travel Planner, built using LangGraph, LangChain, Groq, and ChromaDB. Instead of having one bot handle everything, the work is split across a small team of agents managed by a Supervisor, with owner approval before saving any trip plan.

How the Team Works

Marketing
Handles owner requests (messages starting with Owner:) to draft short travel posts and destination highlights. It does not use any external tools and never invents flight/hotel prices or guarantees weather.

Travel Advisor
Talks to users, answers travel FAQs, and suggests budget-friendly attractions, activities, and tips using get_destination_info, get_budget_tips, and search_faq. When a user wants to finalize a trip, it collects their name, destination, travel dates, budget, and number of travelers.

Owner Approval & Operations
Once a trip plan has all required details, the graph pauses at owner_approval so the owner can review and type yes or no. If approved, operations saves the trip to data/trips.csv and creates a confirmation summary. If declined, decline sends a polite message to the user.

Shared State (TeamState)

To keep things clean, each key in the shared state has a clear owner:

message: set by the app, read by the supervisor, travel advisor, and marketing.

reply: written by whichever agent responds, shown to the user.

trip: written only by travel_advisor, read by owner_approval and operations.

approved: written by owner_approval, read by supervisor.

itinerary: written only by operations.

post: written only by marketing.

done and next: used by the supervisor to track progress and decide who runs next.

Files in This Folder

tools.py — sets up the Groq LLM, destination data, budget tips, ChromaDB FAQ search, and save_trip.

agents.py — defines travel_advisor, marketing, owner_approval, operations, and decline.

team.py — defines TeamState, the supervisor (code rules first, then LLM decision), and the LangGraph flow.

app.py — runs the terminal chat loop, handles owner approval prompts, logs steps to team.log, and catches GraphRecursionError with recursion_limit: 15.

Running the Project

Install the requirements and run app.py (make sure your GROQ_API_KEY is in .env):

pip install -r requirements.txt
python app.py


Example Prompts to Try

Do you guarantee weather or flight prices?

I'm Kiran, 2 travelers, Goa from 10 Jan to 13 Jan, budget

Owner: write a weekend post for Munnar
