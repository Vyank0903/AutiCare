import streamlit as st
import re
import random
from datetime import datetime

from app.auth import authenticate, register_user, hash_pw
from app.db import get_conn
from app.helpers import t


# HELPERS

def is_valid_username_or_email(value):
    if "@" in value:
        return re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', value)
    return len(value) >= 4


def generate_otp():
    return str(random.randint(100000, 999999))

# LOGIN / REGISTER PAGE

def login_page():
    st.title(t("title"))
    
    # Auto switch control
    default_tab = 1 if st.session_state.get("switch_to_login") else 0

    tabs = st.tabs([
        "🔐 Login",
        "🆕 Register (New Parent)",
        "❓ Forgot Password"
    ])

    # LOGIN TAB

    with tabs[0]:
        st.subheader("Login")

        with st.form("login_form"):
            email = st.text_input("Username / Email")
            password = st.text_input("Password", type="password")
            remember = st.checkbox("Remember me")

            if st.form_submit_button("Login"):
                user = authenticate(email, password)
                if user:
                    st.session_state.user = user
                    st.session_state.remember = remember
                    st.session_state.page = (
                        "parent" if user["role"] == "parent" else "admin"
                    )
                    st.rerun()
                else:
                    st.error("Invalid credentials.")


    # REGISTER TAB
    with tabs[1]:
        st.subheader("Create Parent Account")

        with st.form("register_form"):
            email = st.text_input("Username / Email")
            password = st.text_input("Password", type="password")
            confirm = st.text_input("Confirm Password", type="password")

            if st.form_submit_button("Register"):
                if not is_valid_username_or_email(email):
                    st.error("Enter a valid username or email.")
                elif password != confirm:
                    st.error("Passwords do not match.")
                elif len(password) < 6:
                    st.error("Password must be at least 6 characters.")
                elif register_user(email, password):
                    st.success("Registered successfully! Please login.")
                    st.session_state.switch_to_login = True
                    st.rerun()
                else:
                    st.error("Email already registered.")

    # FORGOT PASSWORD TAB

    with tabs[2]:
        st.subheader("Reset Password")

        conn = get_conn()
        c = conn.cursor()

        email = st.text_input("Registered Username / Email")

        if st.button("Send OTP"):
            if not is_valid_username_or_email(email):
                st.error("Enter a valid username or email.")
            else:
                otp = generate_otp()
                c.execute("""
                    INSERT OR REPLACE INTO password_reset
                    VALUES (?,?,?)
                """, (email, otp, datetime.now().isoformat()))
                conn.commit()
                st.session_state.reset_email = email
                st.session_state.otp_sent = True
                st.info(f"🔐 OTP (demo): {otp}")

        if st.session_state.get("otp_sent"):
            otp_input = st.text_input("Enter OTP")
            new_pass = st.text_input("New Password", type="password")
            confirm = st.text_input("Confirm New Password", type="password")

            if st.button("Reset Password"):
                c.execute(
                    "SELECT otp FROM password_reset WHERE username=?",
                    (st.session_state.reset_email,)
                )
                saved_otp = c.fetchone()

                if not saved_otp or otp_input != saved_otp[0]:
                    st.error("Invalid OTP.")
                elif new_pass != confirm:
                    st.error("Passwords do not match.")
                else:
                    c.execute(
                        "UPDATE users SET password_hash=? WHERE username=?",
                        (hash_pw(new_pass), st.session_state.reset_email)
                    )
                    c.execute(
                        "DELETE FROM password_reset WHERE username=?",
                        (st.session_state.reset_email,)
                    )
                    conn.commit()
                    st.success("Password reset successful. Please login.")
                    st.session_state.clear()
                    st.rerun()
