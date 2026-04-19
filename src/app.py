import streamlit as st
import base64
from pathlib import Path
from agent_flow import AgentFlow
from config import APP_TITLE, APP_ICON, APP_LAYOUT

def get_base64_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode()


st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout=APP_LAYOUT
)



st.title(f"{APP_ICON} {APP_TITLE}")
st.caption("Ask about delivery change requests or order-change policy rules.")

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Hello. I can help with distributor delivery change requests "
                "and policy-related questions. Please share your request."
            )
        }
    ]

if "pending_action" not in st.session_state:
    st.session_state.pending_action = None


@st.cache_resource
def load_agent():
    return AgentFlow()


agent = load_agent()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# -------------------------
# Confirm / Cancel buttons
# -------------------------
if st.session_state.pending_action is not None:
    col1, col2 = st.columns(2)

    with col1:
        if st.button("✅ Confirm", use_container_width=True):
            result = agent.handle_confirmation(st.session_state.pending_action)
            st.session_state.pending_action = result["pending_action"]

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": result["message"]
                }
            )
            st.rerun()

    with col2:
        if st.button("❌ Cancel", use_container_width=True):
            st.session_state.pending_action = None
            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": "Okay. I did not make any changes."
                }
            )
            st.rerun()


user_query = st.chat_input("Type your request here...")

if user_query:
    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_query
        }
    )

    result = agent.route(
        user_query=user_query,
        pending_action=st.session_state.pending_action
    )

    st.session_state.pending_action = result["pending_action"]

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": result["message"]
        }
    )

    st.rerun()