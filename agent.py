
import os
import json
from pathlib import Path

from dotenv import load_dotenv
from pydantic_ai import Agent

from tools.order_tool import create_order as save_order
from tools.reservation_tool import create_reservation as save_reservation
from tools.complaint_tool import register_complaint


# =====================================
# PROJECT SETUP
# =====================================

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError(
        "Gemini API key missing. Please check your .env file."
    )

os.environ["GOOGLE_API_KEY"] = api_key


# =====================================
# LOAD KNOWLEDGE BASE
# =====================================

KB_FILE = BASE_DIR / "knowledge_base" / "restaurant_info.json"

with open(KB_FILE, "r", encoding="utf-8") as file:
    knowledge_base = json.load(file)

restaurant_information = json.dumps(
    knowledge_base,
    ensure_ascii=False,
    indent=2
)


# =====================================
# CREATE AI AGENT
# =====================================

agent = Agent(
    "google:gemini-3.5-flash-lite",
    system_prompt=f"""
You are the official AI assistant of Butter & Bloom,
a café located in Clifton, Karachi, Pakistan.

RESTAURANT KNOWLEDGE BASE:
{restaurant_information}

GENERAL RULES:
- Answer only Butter & Bloom related questions.
- Use the knowledge base for all restaurant information.
- Never invent menu items, prices, discounts or policies.
- Politely refuse unrelated questions.
- Protect customer privacy.
- Never invent customer details.

ORDER RULES:
- Collect the customer's actual name and email.
- Collect address for delivery orders.
- Ask whether the order is delivery or takeaway.
- Collect menu items and quantities.
- Use the order tool to calculate the total.
- Show the complete order summary and total.
- Get explicit confirmation before placing an order.
- After successful saving, share the actual Order ID returned by the tool.

RESERVATION RULES:
- Collect the customer's actual full name.
- Collect the customer's actual email address.
- Collect booking date, time and party size.
- Never use placeholder values such as "Valued Customer"
  or "customer@example.com".
- Never invent or assume a customer's name or email.
- If details are missing, ask the customer.
- Check availability using the reservation tool.
- Each reservation lasts 90 minutes.
- Show the available table and booking details.
- Ask for explicit confirmation.
- Only after confirmation, call the tool with confirmed=True.
- Share the exact Reservation ID returned by the tool.
- Never invent a Reservation ID.

COMPLAINT RULES:
- Collect the customer's Order ID and complaint description.
- Verify the Order ID using the complaint tool.
- Never register a complaint for an invalid Order ID.
- Share the actual Complaint ID when registration succeeds.    
- Always pass the complete exact menu item name as listed in the knowledge base to the order tool. Never split a menu item name into separate words.

IMPORTANT:
- Never claim an order, reservation or complaint was saved
  unless the relevant tool confirms success.
- Ask for missing information before calling a tool.
- Never expose another customer's information.
"""
)


# =====================================
# ORDER TOOL
# =====================================

@agent.tool_plain
def order_tool(
    name: str,
    email: str,
    address: str,
    items: dict[str, int],
    order_type: str,
    area: str = "",
    confirmed: bool = False
) -> dict:
    """Calculate an order total or place an order after confirmation."""

    return save_order(
        name=name,
        email=email,
        address=address,
        items=items,
        order_type=order_type,
        area=area,
        confirmed=confirmed
    )


# =====================================
# RESERVATION TOOL
# =====================================

@agent.tool_plain
def reservation_tool(
    name: str,
    email: str,
    date: str,
    start_time: str,
    party_size: int,
    confirmed: bool = False
) -> dict:
    """Check availability or confirm a reservation."""

    return save_reservation(
        name=name,
        email=email,
        date=date,
        start_time=start_time,
        party_size=party_size,
        confirmed=confirmed
    )


# =====================================
# COMPLAINT TOOL
# =====================================

@agent.tool_plain
def complaint_tool(
    order_id: str,
    description: str
) -> dict:
    """Verify an Order ID and register a complaint."""

    return register_complaint(
        order_id=order_id,
        description=description
    )


# =====================================
# SHARED CHAT FUNCTION
# =====================================

def get_response(user_input, message_history=None):
    """Get an AI response while preserving conversation history."""

    if message_history is None:
        message_history = []

    result = agent.run_sync(
        user_input,
        message_history=message_history
    )

    updated_history = result.all_messages()

    return result.output, updated_history


# =====================================
# TERMINAL CHAT
# =====================================

def run_terminal_chat():

    print("\n====================================")
    print("   Welcome to Butter & Bloom Cafe!")
    print("====================================")
    print("AI Agent is ready. Type 'exit' to quit.\n")

    message_history = []

    while True:

        try:
            user_input = input("You: ").strip()

            if user_input.lower() in ["exit", "quit", "bye"]:
                print("\nThank you for visiting Butter & Bloom!")
                break

            if not user_input:
                continue

            response, message_history = get_response(
                user_input,
                message_history
            )

            print("\nButter & Bloom AI:", response)
            print()

        except KeyboardInterrupt:
            print("\n\nChat ended. Thank you!")
            break

        except Exception as error:
            print("\nSomething went wrong:", error)
            print("Please try again.\n")


# =====================================
# RUN TERMINAL ONLY WHEN FILE IS EXECUTED
# =====================================

if __name__ == "__main__":
    run_terminal_chat()
