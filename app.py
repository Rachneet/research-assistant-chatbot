from datetime import datetime
import streamlit as st
from src.agent.framework import ResearchAssistantAgent

# Initialize the Streamlit app
st.title("Research Assistant Chatbot")

# =========================================
# Styling the UI
# =========================================
# Configure page
st.set_page_config(
    page_title="Research Assistant AI",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for enhanced styling
st.markdown("""
<style>
    /* Main container styling */
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
        color: white;
    }

    /* Chat message styling */
    .user-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 15px 20px;
        border-radius: 20px 20px 5px 20px;
        margin: 10px 0;
        margin-left: 20%;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        animation: slideInRight 0.3s ease-out;
    }

    .agent-message {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
        padding: 15px 20px;
        border-radius: 20px 20px 20px 5px;
        margin: 10px 0;
        margin-right: 20%;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        animation: slideInLeft 0.3s ease-out;
    }

    /* Animations */
    @keyframes slideInRight {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }

    @keyframes slideInLeft {
        from { transform: translateX(-100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }

    /* Typing indicator */
    .typing-indicator {
        background: #f0f0f0;
        padding: 15px 20px;
        border-radius: 20px;
        margin: 10px 0;
        margin-right: 20%;
        display: flex;
        align-items: center;
        animation: pulse 1.5s ease-in-out infinite;
    }

    @keyframes pulse {
        0%, 100% { opacity: 0.7; }
        50% { opacity: 1; }
    }

    /* Sidebar styling */
    .sidebar-content {
        background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        margin-bottom: 1rem;
    }

    /* Statistics cards */
    .stat-card {
        background: white;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        text-align: center;
        margin: 0.5rem 0;
    }

    /* Input styling */
    .stTextInput > div > div > input {
        border-radius: 25px;
        border: 2px solid #667eea;
        padding: 10px 15px;
    }

    /* Button styling */
    .stButton > button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 25px;
        border: none;
        padding: 10px 30px;
        font-weight: bold;
        transition: all 0.3s ease;
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 10px rgba(0,0,0,0.2);
    }

    /* Clear chat button */
    .clear-button {
        background: linear-gradient(90deg, #ff6b6b 0%, #ee5a52 100%);
        color: white;
        border-radius: 25px;
        border: none;
        padding: 8px 20px;
        font-weight: bold;
        cursor: pointer;
    }
</style>
""", unsafe_allow_html=True)


if "messages" not in st.session_state:
    st.session_state["messages"] = []
if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []
if "is_typing" not in st.session_state:
    st.session_state["is_typing"] = False

# Sidebar
with st.sidebar:
    st.markdown("""
    <div class="sidebar-content">
        <h2>🔬 ResaroAI Research Assistant</h2>
        <p>Your AI-powered research companion</p>
    </div>
    """, unsafe_allow_html=True)

    # Statistics
    total_messages = len(st.session_state["messages"])
    st.markdown(f"""
    <div class="stat-card">
        <h3>{total_messages}</h3>
        <p>Messages Exchanged</p>
    </div>
    """, unsafe_allow_html=True)

    # Session info
    if st.session_state["messages"]:
        first_message_time = datetime.now().strftime("%H:%M")
        st.markdown(f"""
        <div class="stat-card">
            <h3>{first_message_time}</h3>
            <p>Session Started</p>
        </div>
        """, unsafe_allow_html=True)

    # Clear chat button
    if st.button("🗑️ Clear Chat", key="clear_chat"):
        st.session_state["messages"] = []
        st.session_state["chat_history"] = []
        st.rerun()


# Example questions for the user to choose from
example_questions = [
    "Select an example question...",
    "Please generate a company briefing for Tesla.",
    "Please generate a company briefing for Apple.",
]

selected_example = st.selectbox("Choose an example to get started or ask your own:", example_questions)

# Get the user's input
user_input = st.text_input(
    "Ask a question:",
    value=selected_example if selected_example != "Select an example question..." else "",
    placeholder="e.g., Generate a company briefing for Tesla"
)

# Check if an example was clicked
if "example_input" in st.session_state:
    user_input = st.session_state["example_input"]
    # Clear the example input so it doesn't get stuck
    del st.session_state["example_input"]


def get_response(input_text: str) -> str:
    """
    Function to get the response from the agent executor.
    This is a placeholder function. Replace with actual agent invocation logic.
    """
    try:
        agent_executor = ResearchAssistantAgent()
        response = agent_executor.execute_task(
            instruction=input_text,
        )["result"]
        return response["output"]

    except Exception as e:
        # Handle exceptions and return a user-friendly error message
        # st.error(f"An error occurred while processing your request: {e}")
        return "Sorry, I couldn't process your request at the moment. Please try again later."


# Send the user's input to the agent and get the response, add both to the session state
if st.button("Send") and user_input.strip():
    st.session_state["messages"].append({"User": user_input})
    response = get_response(user_input.strip())
    st.session_state["messages"].append({"Agent": response})


for message in st.session_state["messages"]:
    role = list(message.keys())[0]
    content = list(message.values())[0]

    if role == "User":
        # User message with light blue background
        st.markdown(
            f"""
            <div style="background-color: #e3f2fd; padding: 10px; border-radius: 10px; margin: 5px 0;">
                <strong>👤 You:</strong> {content}
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        # Agent message with light gray background
        st.markdown(
            f"""
            <div style="background-color: #f5f5f5; padding: 10px; border-radius: 10px; margin: 5px 0;">
                <strong>🤖 Agent:</strong>
            </div>
            """,
            unsafe_allow_html=True
        )
        # Use st.markdown for the formatted content (supports markdown formatting)
        st.markdown(content)
