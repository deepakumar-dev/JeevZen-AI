import streamlit as st
from PIL import Image
from datetime import datetime
from collections import Counter

from services.gemini_service import (
    analyze_message,
    analyze_screenshot,
    analyze_link,
    analyze_job_offer,
    analyze_voice,
)

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================
st.set_page_config(
    page_title="JeevShield AI | Digital Safety",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================================================
# 2. SESSION STATE
# =========================================================
if "current_page" not in st.session_state:
    st.session_state.current_page = "Dashboard"

if "analysis_history" not in st.session_state:
    st.session_state.analysis_history = []


def go_to(page: str) -> None:
    st.session_state.current_page = page


# =========================================================
# 3. LOAD CUSTOM CSS
# =========================================================
def load_css() -> None:
    css_path = "assets/style.css"
    try:
        with open(css_path, "r", encoding="utf-8") as css_file:
            st.markdown(
                f"<style>{css_file.read()}</style>",
                unsafe_allow_html=True,
            )
    except FileNotFoundError:
        st.warning("Could not find assets/style.css. Check your project folders.")


load_css()


# =========================================================
# 4. SHARED HELPERS
# =========================================================
def save_analysis(module_name: str) -> None:
    """Save a small activity record for the current app session."""
    st.session_state.analysis_history.insert(
        0,
        {
            "module": module_name,
            "time": datetime.now().strftime("%d %b %Y, %I:%M %p"),
        },
    )
    st.session_state.analysis_history = st.session_state.analysis_history[:20]


def run_analysis(module_name: str, analysis_function, *args, **kwargs) -> None:
    """Run one of the existing Gemini service functions and display its report."""
    try:
        with st.spinner(f"JeevShield AI is analysing your {module_name.lower()}..."):
            result = analysis_function(*args, **kwargs)

        if not result or not str(result).strip():
            st.warning("The AI returned an empty response. Please try again.")
            return

        save_analysis(module_name)
        st.success("Analysis completed.")

        st.markdown(
            """
            <div class="result-heading">
                <span>🛡️</span> JeevShield AI Analysis Report
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(result)

    except Exception as error:
        st.error(f"Unable to analyse the {module_name.lower()}.")
        st.exception(error)