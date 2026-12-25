
import streamlit as st
from agent import get_response


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="Butter & Bloom | Café Assistant",
    page_icon="☕",
    layout="centered",
    initial_sidebar_state="expanded"
)


# =====================================
# CUSTOM CSS
# =====================================

st.markdown("""
<style>

.stApp {
    background-color: #FFF9EF;
}

header[data-testid="stHeader"] {
    background-color: #FFF9EF;
}

section[data-testid="stSidebar"] {
    background-color: #F5E8D2;
}

.brand-title {
    color: #72533D;
    font-size: 34px;
    font-weight: 800;
    text-align: center;
    margin-bottom: 0px;
    letter-spacing: 1px;
}

.brand-subtitle {
    color: #A17B5B;
    text-align: center;
    font-size: 14px;
    margin-top: 5px;
}

.welcome-box {
    background-color: #F8EBD9;
    border: 1px solid #E8D5BC;
    border-radius: 18px;
    padding: 22px;
    text-align: center;
    margin: 20px 0;
}

.welcome-box h3 {
    color: #72533D;
}

.welcome-box p {
    color: #80664F;
}

div[data-testid="stChatMessage"] {
    background-color: #FFFDF8;
    border: 1px solid #EFE3D2;
    border-radius: 16px;
    padding: 12px;
    margin-bottom: 12px;
}

.stChatInput textarea {
    background-color: #FFFDF8;
}

div.stButton > button {
    background-color: #D9B77E;
    color: #493626;
    border: none;
    border-radius: 12px;
    font-weight: 600;
}

div.stButton > button:hover {
    background-color: #C9A46B;
    color: white;
}

.footer {
    color: #A18A73;
    text-align: center;
    font-size: 12px;
    padding: 20px;
}

</style>
""", unsafe_allow_html=True)


# =====================================
# SESSION STATE
# =====================================

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Hello! Welcome to Butter & Bloom! ☕🌸\n\n"
                "I'm your café assistant. I can help you with our "
                "menu, prices, food orders, table reservations, "
                "and complaints.\n\n"
                "How may I help you today?"
            )
        }
    ]

if "agent_history" not in st.session_state:
    st.session_state.agent_history = []


# =====================================
# SIDEBAR
# =====================================

with st.sidebar:

    st.markdown(
        "<h2 style='color:#72533D;'>☕ Butter & Bloom</h2>",
        unsafe_allow_html=True
    )

    st.caption("Your cozy café assistant")

    st.divider()

    st.markdown("### 🌸 How can I help?")

    st.markdown("""
    - 🍰 Explore our menu
    - 🛍️ Place a food order
    - 🪑 Reserve a table
    - 💬 Register a complaint
    - ℹ️ Ask about café information
    """)

    st.divider()

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "Hello! Welcome back to Butter & Bloom! ☕🌸 "
                    "How may I help you today?"
                )
            }
        ]

        st.session_state.agent_history = []
        st.rerun()

    st.divider()

    st.caption("Freshly baked happiness, served with love. 💛")


# =====================================
# MAIN CHAT INTERFACE
# =====================================

st.markdown(
    "<div class='brand-title'>Butter & Bloom</div>",
    unsafe_allow_html=True
)

st.markdown(
    "<div class='brand-subtitle'>"
    "☕ Your Personal Café Assistant 🌸"
    "</div>",
    unsafe_allow_html=True
)

st.markdown("""
<div class="welcome-box">
    <h3>Welcome to our little café! 💛</h3>
    <p>
        Chat with us to explore our menu, order your favourites,
        reserve a table, or get assistance.
    </p>
</div>
""", unsafe_allow_html=True)


# =====================================
# DISPLAY CHAT HISTORY
# =====================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# =====================================
# CHAT INPUT AND AI RESPONSE
# =====================================

user_input = st.chat_input(
    "Message Butter & Bloom..."
)

if user_input:

    # Save customer message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    # Get response from Pydantic AI agent
    with st.spinner("Butter & Bloom is preparing your response... ☕"):

        try:

            response, updated_history = get_response(
                user_input,
                st.session_state.agent_history
            )

            # Update AI conversation history
            st.session_state.agent_history = updated_history

            # Save assistant response
            st.session_state.messages.append({
                "role": "assistant",
                "content": str(response)
            })

        except Exception as error:

            st.session_state.messages.append({
                "role": "assistant",
                "content": (
                    "Sorry! Something went wrong while processing "
                    "your request. Please try again.\n\n"
                    f"Error: {error}"
                )
            })

    st.rerun()


# =====================================
# FOOTER
# =====================================

st.markdown("""
<div class="footer">
    Made with 💛 by Butter & Bloom | Karachi, Pakistan
</div>
""", unsafe_allow_html=True)
