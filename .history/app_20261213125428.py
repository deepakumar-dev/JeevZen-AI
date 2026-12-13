import streamlit as st
from PIL import Image
from services.gemini_service import (
    analyze_message,
    analyze_screenshot,
    analyze_link
)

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


# Screenshot Analysis Module
elif module == "Screenshot Analysis":

    st.write(
        "Upload a suspicious SMS, WhatsApp conversation, "
        "payment notification or job offer screenshot."
    )

    uploaded_file = st.file_uploader(
        "Upload your screenshot",
        type=["png", "jpg", "jpeg", "webp"]
    )

    if uploaded_file is not None:

        try:
            image = Image.open(uploaded_file).convert("RGB")

            st.image(
                image,
                caption="Uploaded Screenshot",
                use_container_width=True
            )

            if st.button(
                "Analyse Screenshot",
                type="primary"
            ):

                with st.spinner(
                    "JeevShield AI is analysing your screenshot..."
                ):
                    result = analyze_screenshot(image)

                    st.success(
                        "Screenshot analysis completed!"
                    )

                    st.subheader("Screenshot Scam Analysis")

                    st.markdown(result)

        except Exception as error:
            st.error("Unable to process the screenshot.")
            st.exception(error)


# Link Analysis Module
elif module == "Link Analysis":

    st.write(
        "Paste a suspicious website URL to check "
        "for possible phishing and scam indicators."
    )

    url = st.text_input(
        "Enter website URL",
        placeholder="https://example.com"
    )

    st.warning(
        "The website will not be opened. "
        "Only its URL structure will be analysed."
    )

    if st.button("Analyse Link", type="primary"):

        if not url.strip():
            st.warning("Please enter a URL first.")

        else:
            with st.spinner(
                "JeevShield AI is analysing the URL..."
            ):
                try:
                    result = analyze_link(url)

                    st.success("Link analysis completed!")

                    st.subheader("URL Scam Analysis")

                    st.markdown(result)

                except Exception as error:
                    st.error("Unable to analyse the URL.")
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