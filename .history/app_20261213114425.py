
import streamlit as st
from services.gemini_service import analyze_message

# Page configuration
st.set_page_config(
    page_title="JeevShield AI",
    page_icon="🛡️",
    layout="wide"
)

# Application heading
st.title("🛡️ JeevShield AI")

st.subheader(
    "Multimodal AI-Powered Scam Detection & Safety Assistant"
)

st.write(
    "Your digital safety companion. "
    "Identify suspicious messages, links, job offers and more."
)

st.divider()

# Language selection
st.sidebar.title("Settings")

language = st.sidebar.selectbox(
    "Choose your language",
    ["English", "Tamil"]
)

# Navigation
st.sidebar.title("Analysis Modules")

module = st.sidebar.radio(
    "Select an analysis type",
    [
        "Message Analysis",
        "Screenshot Analysis",
        "Link Analysis",
        "Job Scam Analysis",
        "Voice Scam Analysis"
    ]
)

st.header(module)

# Initial message analysis interface
if module == "Message Analysis":

    st.write(
        "Paste a suspicious SMS, WhatsApp message "
        "or other digital communication below."
    )

    message = st.text_area(
        "Enter suspicious message",
        placeholder="Paste your message here...",
        height=180
    )

    if st.button("Analyse Message", type="primary"):

        if not message.strip():
            st.warning("Please enter a message first.")

        else:
            st.info(
                "Your message has been received. "
                "The Gemini AI analysis engine will be "
                "connected in a later development step."
            )

# Other modules are not implemented yet
else:
    st.info(
        f"{module} interface will be developed "
        "in a later phase."
    )

# Footer
st.divider()

st.caption(
    "JeevShield AI | Digital Safety Assistant | Under Development"
)
