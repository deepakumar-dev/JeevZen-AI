import streamlit as st
from PIL import Image

from services.gemini_service import (
    analyze_message,
    analyze_screenshot,
    analyze_link,
    analyze_job_offer,
    analyze_voice
)
# Load custom CSS theme
def load_css():
    with open("assets/style.css", "r", encoding="utf-8") as file:
        st.markdown(
            f"<style>{file.read()}</style>",
            unsafe_allow_html=True
        )

# ------------------------------------
# 1. PAGE CONFIGURATION
# ------------------------------------

st.set_page_config(
    page_title="JeevShield AI",
    page_icon="🛡️",
    layout="wide"
)
load_css()python -m streamlit run app.py


# ------------------------------------
# 2. APPLICATION HEADING
# ------------------------------------

st.title("🛡️ JeevShield AI")

st.subheader(
    "Multimodal AI-Powered Scam Detection & Safety Assistant"
)

st.write(
    "Your digital safety companion. "
    "Identify suspicious messages, links, job offers and more."
)

st.divider()


# ------------------------------------
# 3. LANGUAGE SELECTION
# ------------------------------------

st.sidebar.title("Settings")

language = st.sidebar.selectbox(
    "Choose your language",
    ["English", "Tamil"]
)


# ------------------------------------
# 4. NAVIGATION
# ------------------------------------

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


# ------------------------------------
# 5. MESSAGE ANALYSIS
# ------------------------------------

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


# ------------------------------------
# 6. SCREENSHOT ANALYSIS
# ------------------------------------

elif module == "Screenshot Analysis":

    st.write(
        "Upload a suspicious SMS, WhatsApp conversation, "
        "payment notification or job offer screenshot."
    )

    uploaded_file = st.file_uploader(
        "Upload your screenshot",
        type=["png", "jpg", "jpeg", "webp"],
        key="screenshot_upload"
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


# ------------------------------------
# 7. LINK ANALYSIS
# ------------------------------------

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


# ------------------------------------
# 8. JOB SCAM ANALYSIS
# ------------------------------------

elif module == "Job Scam Analysis":

    st.write(
        "Analyse suspicious job offers, recruitment messages, "
        "registration fees and interview communications."
    )

    job_message = st.text_area(
        "Enter job offer or recruitment message",
        placeholder=(
            "Paste the job offer, recruiter message "
            "or interview communication here..."
        ),
        height=200
    )

    st.info(
        "JeevShield AI examines recruitment-related warning signs. "
        "It does not independently verify company identities."
    )

    if st.button(
        "Analyse Job Offer",
        type="primary"
    ):

        if not job_message.strip():

            st.warning(
                "Please enter a job offer or recruitment message."
            )

        else:

            with st.spinner(
                "JeevShield AI is analysing the job offer..."
            ):

                try:

                    result = analyze_job_offer(job_message)

                    st.success(
                        "Job scam analysis completed!"
                    )

                    st.subheader("Job Scam Analysis Report")

                    st.markdown(result)

                except Exception as error:

                    st.error(
                        "Unable to analyse the job offer."
                    )

                    st.exception(error)


# ------------------------------------
# 9. VOICE SCAM ANALYSIS
# ------------------------------------

elif module == "Voice Scam Analysis":

    st.write(
        "Upload a suspicious voice recording or phone-call "
        "audio to identify possible voice scam indicators."
    )

    st.info(
        "Audio analysis examines spoken content. "
        "It cannot independently verify a caller's identity "
        "or prove that a voice is AI-generated."
    )

    uploaded_audio = st.file_uploader(
        "Upload audio recording",
        type=[
            "mp3",
            "wav",
            "aac",
            "ogg",
            "flac",
            "m4a"
        ],
        key="voice_upload"
    )

    if uploaded_audio is not None:

        st.audio(uploaded_audio)

        if st.button(
            "Analyse Voice Recording",
            type="primary"
        ):

            with st.spinner(
                "JeevShield AI is analysing the audio..."
            ):

                try:

                    result = analyze_voice(
                        audio_bytes=uploaded_audio.getvalue(),
                        mime_type=uploaded_audio.type
                    )

                    st.success(
                        "Voice analysis completed!"
                    )

                    st.subheader("Voice Scam Analysis Report")

                    st.markdown(result)

                except Exception as error:

                    st.error(
                        "Unable to analyse the audio recording."
                    )

                    st.exception(error)


# ------------------------------------
# 10. FOOTER
# ------------------------------------

st.divider()

st.caption(
    "JeevShield AI | Digital Safety Assistant | Under Development"
)