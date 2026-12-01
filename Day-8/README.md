🌍 SmartTrip – AI-Powered Travel Planner (Day 8)

📌 About the Project

SmartTrip is an AI-powered travel planning workforce built with LangGraph, LangChain, Groq, and ChromaDB.

Instead of a single bot doing everything, Day 8 upgrades SmartTrip into a coordinated team of specialized agents managed by a Supervisor, with human-in-the-loop owner approval before finalizing any trip plan.

The main goal of SmartTrip is to make travel planning simple, budget-friendly, and reliable.

🎯 Problem Statement

Planning a trip can be time-consuming and confusing. Both travelers and travel planners often face difficulties with:

Answering repeated travel and policy questions all day.

Finding budget-friendly tourist destinations, attractions, and activities.

Collecting complete trip details (destination, dates, budget, travelers) without missing information.

Writing promotional travel posts regularly.

Saving confirmed trip plans and sending clean confirmations.

SmartTrip solves these problems by splitting the work across a structured AI team.

💡 Our Solution

SmartTrip uses a Supervisor Pattern where one central manager routes every request to the right specialist agent:

Marketing Agent: Drafts short, warm travel posts and destination highlights when the owner asks (messages starting with Owner:).

Travel Advisor Agent: Answers travel FAQs, suggests attractions, activities, and budget-friendly tips using tools (get_destination_info, get_budget_tips, search_faq), and collects complete trip details.

Owner Approval (interrupt()): Pauses before saving any trip plan so the owner can review and approve (yes / no).

Operations Agent: Saves approved trip plans to data/trips.csv and generates a clean trip confirmation summary.

Decline Node: Sends a polite fallback message if the owner declines the plan.

🛡️ Rules & Safety Guardrails

Never invent flight or hotel prices.

Never guarantee weather conditions.

Reply politely in under 60 words using simple English and bullet points when needed.

Code Rules First: The Supervisor uses fast code rules for clear end states and calls the LLM only when judgement is needed.

Recursion Limit & Logging: recursion_limit: 15 prevents infinite loops, and team.log records every decision and reason.

📁 Project Structure

tools.py — LLM setup, destination guide, budget tips, ChromaDB FAQ search, and save_trip CSV writer.

agents.py — travel_advisor, marketing, owner_approval, operations, and decline nodes.

team.py — TeamState shared-state contract, supervisor, and LangGraph workflow.

app.py — Terminal chat loop, owner approval prompt, logging, and GraphRecursionError handling.

requirements.txt — Required Python packages.

▶️ How to Run

Install dependencies: pip install -r requirements.txt

Add your GROQ_API_KEY inside .env

Run the app: python app.py

🧪 Sample Test Prompts

FAQ: Do you guarantee weather or flight prices?

Trip Plan: I'm Kiran, 2 travelers, Goa from 10 Jan to 13 Jan, budget

Marketing: Owner: write a weekend post for Munnar
