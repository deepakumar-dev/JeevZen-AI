
import streamlit as st
from PIL import Image
from services.gemini_service import analyze_message,
analyze_screenshot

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

# Message Analysis Module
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
            with st.spinner(
                "JeevShield AI is analysing your message..."
            ):
                try:
                    result = analyze_message(message)

                    st.success("Analysis completed!")

                    st.subheader("AI Scam Analysis")

                    st.markdown(result)

                except Exception as error:
                    st.error("Unable to analyse the message.")
                    st.exception(error)

# Other modules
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
