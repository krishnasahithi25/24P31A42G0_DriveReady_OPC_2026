
import uuid
from langgraph.types import Command
from graph import graph

def main():

    print("\n======================================")
    print("       SMARTTRIP TRAVEL PLANNER")
    print("======================================")
    print("Welcome to SmartTrip!")
    print("Your AI-powered travel planning assistant.")
    print("Share your destination, travel dates and budget.")
    print("Type 'quit' to exit.")
    print("======================================")

    while True:

        msg = input("\nCustomer: ").strip()

        if msg.lower() == "quit":
            print("\nThank you for choosing SmartTrip!")
            print("Have a wonderful journey!")
            break

        if not msg:
            print("Please enter your travel requirements.")
            continue

        config = {
            "configurable": {
                "thread_id": str(uuid.uuid4())
            }
        }

        try:

            result = graph.invoke(
                {"message": msg},
                config
            )

            if "__interrupt__" in result:

                trip = result["__interrupt__"][0].value["order"]

                print("\n========== TRAVEL PLAN DETAILS ==========")
                print("Customer Name :", trip.get("name", "N/A"))
                print("Destination   :", trip.get("destination", "N/A"))
                print("Travel Dates  :", trip.get("date", "N/A"))
                print("Budget        :", trip.get("budget", "N/A"))
                print("Travelers     :", trip.get("travelers", "N/A"))
                print("=========================================")

                answer = input(
                    "\nOWNER: Approve this travel plan? (yes/no): "
                ).strip().lower()

                result = graph.invoke(
                    Command(resume=answer),
                    config
                )

            print("\nSmartTrip Bot:", result["reply"])

        except Exception as e:

            print("\nSmartTrip Bot:")
            print(
                "Sorry, I couldn't process your travel request."
                " Please share your destination, travel dates and budget."
            )
            print("Error:", e)


if __name__ == "__main__":
    main()
