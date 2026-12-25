# 💛 Butter & Bloom – AI Restaurant Assistant

Butter & Bloom is an AI-powered restaurant assistant built using **Python, Pydantic AI, Google Gemini, and Streamlit**.

It helps customers explore the restaurant menu, place food orders, reserve tables, and register complaints through a conversational chat interface.

## ✨ Features

- **Restaurant Information:** Answers questions about the restaurant, menu, prices, and opening hours.
- **Food Ordering:** Collects customer details, calculates order totals, and saves confirmed orders.
- **Table Reservations:** Checks table availability and prevents overlapping bookings.
- **Complaint Registration:** Registers complaints using a valid Order ID.
- **Input Validation:** Validates email addresses, quantities, reservation dates, and opening hours.
- **Privacy:** Keeps API keys in environment variables and protects customer records.
- **Scope Control:** Responds only to questions related to Butter & Bloom.

## 🛠️ Technologies Used

- Python 3.11
- Pydantic AI
- Google Gemini API
- Streamlit
- Python-dotenv
- JSON and CSV

## 📁 Project Structure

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
├── agent.py
├── streamlit_app.py
├── requirements.txt
├── .env
└── .gitignore
```

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/ameenari29-lab/BUTTER-AND-BLOOM.git
cd BUTTER-AND-BLOOM
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure API key

Create a `.env` file in the project root directory:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Replace the placeholder with your own Gemini API key.

**Never upload your `.env` file or API key to GitHub.**

## 🚀 Run the Application

Start the Streamlit application:

```bash
python -m streamlit run streamlit_app.py
```

Open the local URL displayed in your terminal, usually:

`http://localhost:8501`

## 🧪 Tested Features

- Restaurant menu and opening hours queries.
- Order creation and confirmation.
- Reservation availability and confirmation.
- Complaint registration with valid Order ID.
- Invalid email rejection.
- Zero quantity rejection.
- Past reservation rejection.
- Reservations outside opening hours.
- Minimum delivery order validation.
- Off-topic question rejection.

## 🏪 Restaurant Information

**Butter & Bloom**

A cozy café and bakery located in Clifton, Karachi, Pakistan.

The restaurant assistant helps customers with menu information, takeaway and delivery orders, table reservations, and complaints.

## 🔐 Security

- API keys are stored in `.env`.
- `.env` and `.venv` are excluded through `.gitignore`.
- Customer information is used for relevant orders and reservations.
- Customer records are stored locally in CSV files.

## 👨‍💻 Project Purpose

This project was developed as a Generative AI assignment to demonstrate AI agents, tool calling, conversational interfaces, input validation, and data management.

**Made with 💛 by Butter & Bloom | Karachi, Pakistan**
