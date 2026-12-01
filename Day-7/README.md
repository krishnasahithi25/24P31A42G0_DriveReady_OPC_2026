# 🌍 SmartTrip – AI-Powered Travel Planner

## 📌 About the Project

SmartTrip is an AI-powered travel planning assistant that helps users plan their trips easily and efficiently.

Users can share their destination, travel dates, budget, and number of travelers. Based on these details, SmartTrip helps provide suitable travel suggestions and budget-friendly trip ideas.

The main goal of SmartTrip is to make travel planning simple, convenient, and affordable.

## 🎯 Problem Statement

Planning a trip can be time-consuming and confusing. Travelers often face difficulties with:
- Finding suitable tourist destinations.
- Planning activities and sightseeing.
- Managing travel expenses.
- Choosing options according to their budget.
- Organizing trip details in one place.

SmartTrip aims to make this process easier with AI assistance.

## 💡 Our Solution

SmartTrip acts as a virtual travel assistant that understands users' travel requirements and helps them plan their trips.

Users provide their travel details, and the AI assistant processes the information to support personalized travel planning.

## ✨ Key Features

- **AI-Based Assistance:** Understands user travel requirements.
- **Destination Suggestions:** Suggests tourist attractions and places to visit.
- **Budget-Friendly Planning:** Provides suggestions based on the user's budget.
- **Activity Recommendations:** Recommends activities and sightseeing options.
- **Travel Tips:** Shares useful information for travelers.
- **Trip Information Collection:** Collects destination, travel dates, budget, and number of travelers.
- **Owner Approval:** Allows the business owner to review and approve trip requests.
- **Trip Record Management:** Saves approved trip details in a CSV file.

## ⚙️ Technologies Used

- Python – Main programming language.
- LangChain – Connects the application with the language model.
- LangGraph – Manages the AI agent workflow.
- Groq API – Provides access to the language model.
- Pydantic – Validates structured travel information.
- CSV – Stores approved trip records.
- Python-dotenv – Manages environment variables.

## 🔄 How It Works

1. The user starts a conversation with SmartTrip.
2. The user shares their name, destination, travel dates, budget, and number of travelers.
3. The AI extracts the required travel information.
4. The system checks whether all essential details are available.
5. The business owner reviews the trip request.
6. If approved, the trip details are saved in a CSV file.
7. SmartTrip provides a confirmation message.

## 🛠️ Project Structure

```text
SmartTrip/
│
├── app.py             # Main application
├── graph.py           # AI agent workflow
├── tools.py           # Helper functions and CSV storage
├── requirements.txt   # Project dependencies
├── .env               # API key configuration
│
└── data/
    └── trips.csv      # Approved trip records
```

## 🚀 Installation and Setup

### Step 1: Clone the Repository

```bash
git clone YOUR_REPOSITORY_URL
```

### Step 2: Open the Project

```bash
cd SmartTrip
```

### Step 3: Create a Virtual Environment

```bash
python -m venv agenticai
```

### Step 4: Activate the Environment

**Windows PowerShell:**

```powershell
.\agenticai\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Configure the API Key

Create a `.env` file in the project folder:

```env
GROQ_API_KEY=your_groq_api_key
```

Replace the placeholder with your own API key. Do not share or upload your API key publicly.

### Step 7: Run the Application

```bash
python app.py
```

## 💬 Example Interaction

**User:**

I want to visit Goa from December 20 to December 25. My budget is ₹15,000, and there are 2 travelers.

**SmartTrip:**

- Understands the destination and travel dates.
- Extracts the budget and number of travelers.
- Processes the travel request.
- Requests owner approval before saving the trip.

## 🔮 Future Enhancements

- Personalized day-wise travel itineraries.
- Integration with live weather information.
- Hotel and transportation information.
- Interactive maps and route suggestions.
- Web-based user interface.
- Online trip booking support.
- Downloadable travel plans.

## ⚠️ Important Notes

- Flight and hotel prices are not guaranteed.
- Weather conditions may change.
- Users should verify travel prices and availability before booking.
- The current version saves approved trip requests; it does not directly book flights or hotels.

## 🎯 Project Vision

Our vision is to make travel planning smarter, easier, and more accessible through AI.

**SmartTrip – Plan Smart. Travel Better.**
