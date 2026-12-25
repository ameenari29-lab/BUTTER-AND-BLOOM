# Butter & Bloom — AI Restaurant Assistant

An AI-powered restaurant assistant designed for **Butter & Bloom**, a fictional café and bakery based in Clifton, Karachi, Pakistan.

The assistant helps customers explore the menu, place takeaway and delivery orders, reserve tables, and register complaints through a conversational chat interface.

## Features

- **Restaurant Information:** Answers questions about opening hours, menu, prices, and delivery.
- **Order Management:** Collects customer details, calculates order totals, and asks for confirmation before placing orders.
- **Table Reservations:** Checks table availability and prevents overlapping bookings.
- **Complaint Management:** Registers complaints after validating the Order ID.
- **Knowledge Base:** Uses restaurant information stored in JSON.
- **Data Storage:** Saves orders, reservations, and complaints in CSV files.
- **Scope Control:** Handles Butter & Bloom-related questions and rejects unrelated queries.

## Technologies Used

- Python
- Pydantic AI
- Google Gemini
- Streamlit
- JSON
- CSV
- python-dotenv

## Project Structure

```text
BUTTER-AND-BLOOM/
│
├── knowledge_base/
│   └── restaurant_info.json
│
├── tools/
│   ├── order_tool.py
│   ├── reservation_tool.py
│   └── complaint_tool.py
│
├── data/
│   ├── orders.csv
│   ├── reservations.csv
│   └── complaints.csv
│
├── screenshots/
│   ├── homepage.png
│   ├── menu_response.png
│   ├── order_summary.png
│   ├── order_confirmation.png
│   ├── reservation.png
│   ├── reservation_confirmation.png
│   ├── complaint.png
│   └── off_topic.png
│
├── agent.py
├── streamlit_app.py
├── test_cases.md
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Architecture Diagram

```mermaid
flowchart TD
    A[Customer] --> B[Streamlit Chat Interface]
    B --> C[Pydantic AI Agent]
    C <--> D[Google Gemini]
    C --> E[Restaurant Knowledge Base]
    C --> F[Order Tool]
    C --> G[Reservation Tool]
    C --> H[Complaint Tool]
    F --> I[orders.csv]
    G --> J[reservations.csv]
    H --> K[complaints.csv]
    C --> B
    B --> A
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/ameenari29-lab/BUTTER-AND-BLOOM.git
cd BUTTER-AND-BLOOM
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure API Key

Create a `.env` file in the project root and add your Gemini API key:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Never upload your actual API key or `.env` file to GitHub.

### 6. Run the Application

```bash
python -m streamlit run streamlit_app.py
```

The application will open in your browser.

## Screenshots

The following screenshots demonstrate the main features of Butter & Bloom.

### 1. Homepage

![Homepage](screenshots/homepage.png)

### 2. Menu Response

![Menu Response](screenshots/menu_response.png)

### 3. Order Summary

![Order Summary](screenshots/order_summary.png)

### 4. Order Confirmation

![Order Confirmation](screenshots/order_confirmation.png)

### 5. Reservation Summary

![Reservation](screenshots/reservation.png)

### 6. Reservation Confirmation

![Reservation Confirmation](screenshots/reservation_confirmation.png)

### 7. Complaint Registration

![Complaint](screenshots/complaint.png)

### 8. Off-topic Question Handling

![Off-topic Response](screenshots/off_topic.png)

## Data Privacy

- Only fictional customer information is used for demonstration and testing.
- Customer information is used for relevant restaurant operations only.
- API keys and passwords must remain private.
- Customer information is not shared with other customers.

## Demo Video

A 2–3 minute demonstration video showcases the chatbot's main features, including restaurant inquiries, order placement, table reservations, complaint registration, and off-topic question handling.

## Testing

The project includes 10 test cases covering:

- Menu inquiries
- Valid takeaway orders
- Order confirmation
- Reservation processing
- Double-booking prevention
- Past-date reservation rejection
- Invalid Order ID validation
- Complaint registration
- Off-topic question handling

All 10 documented test cases passed during testing.

See [test_cases.md](test_cases.md) for the complete test results.

## Workflow Export

The exported n8n workflow will be added to the GitHub repository as a separate deliverable.

## GitHub Repository

[Butter & Bloom — GitHub Repository](https://github.com/ameenari29-lab/BUTTER-AND-BLOOM)

**Project:** Butter & Bloom  
**Type:** AI-Powered Restaurant Assistant  
**Location:** Clifton, Karachi, Pakistan