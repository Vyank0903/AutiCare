import streamlit as st
from app.db import init_db
from app.pages.login import login_page
from app.pages.parent import parent_dashboard
from app.pages.admin import admin_dashboard
from app.pages.screening import screening_page, screening_flow
from app.pages.results import results_page

def apply_theme():
    theme = st.session_state.get("theme", "light")

    if theme == "dark":
        st.markdown("""
        <style>
        body, .stApp {
            background-color: #0e1117;
            color: #ffffff;
        }
        </style>
        """, unsafe_allow_html=True)

apply_theme()


def main():
    st.set_page_config("AutiCare", layout="centered")

    init_db()

    if "page" not in st.session_state:
        st.session_state.page = "login"

    if st.session_state.page == "login":
        login_page()
    elif st.session_state.page == "parent":
        parent_dashboard()
    elif st.session_state.page == "admin":
        admin_dashboard()
    elif st.session_state.page == "screening":
        screening_page()
    elif st.session_state.page == "screening_flow":
        screening_flow()
    elif st.session_state.page == "results":
        results_page()

if __name__ == "__main__":
    main()
