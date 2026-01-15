import streamlit as st
import json
import pandas as pd
import matplotlib.pyplot as plt
from app.db import get_conn
from app.helpers import t

# DATABASE HELPERS

def save_result_to_db(result):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        """
        INSERT INTO screenings
        (child_id, answers, total_score, risk_level, created_at)
        VALUES (?,?,?,?,?)
        """,
        (
            result.get("child_id"),
            result.get("answers"),
            result.get("total_score", 0),
            result.get("risk_level", "Unknown"),
            result.get("created_at"),
        )
    )
    conn.commit()


def get_child_history(child_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        """
        SELECT total_score, risk_level, created_at
        FROM screenings
        WHERE child_id=?
        ORDER BY created_at
        """,
        (child_id,)
    )
    return c.fetchall()

# COMBINED COMPARISON CHART 

def plot_combined_risk_chart(previous_risk, current_risk):
    risks = ["Low Risk", "Medium Risk", "High Risk"]

    # Percent encoding
    prev_values = [
        100 if previous_risk == r else 0 for r in risks
    ] if previous_risk else [0, 0, 0]

    curr_values = [
        100 if current_risk == r else 0 for r in risks
    ]

    df = pd.DataFrame({
        "Risk Level": risks,
        "Previous": prev_values,
        "Current": curr_values
    })

    x = range(len(risks))
    width = 0.35

    fig, ax = plt.subplots()

    ax.bar(
        [i - width/2 for i in x],
        df["Previous"],
        width,
        label="Previous",
        color="#95a5a6"  # grey
    )

    ax.bar(
        [i + width/2 for i in x],
        df["Current"],
        width,
        label="Current",
        color=["#2ecc71", "#f1c40f", "#e74c3c"]
    )

    ax.set_xticks(x)
    ax.set_xticklabels(risks)
    ax.set_ylabel("Percentage (%)")
    ax.set_title("Risk Level Comparison (Previous vs Current)")
    ax.legend()

    st.pyplot(fig)


def plot_answers_bar(answers):
    if not answers:
        return

    df = pd.DataFrame(
        sorted(answers.items()),
        columns=["Question", "Score"]
    )

    fig, ax = plt.subplots()
    ax.bar(df["Question"].astype(str), df["Score"])
    ax.set_xlabel("Question Number")
    ax.set_ylabel("Score")
    ax.set_title("Answer Score Breakdown")
    st.pyplot(fig)


def plot_score_history(history):
    if len(history) < 2:
        return

    df = pd.DataFrame(history, columns=["Score", "Risk", "Date"])
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    fig, ax = plt.subplots()
    ax.plot(df["Date"], df["Score"], marker="o")
    ax.set_xlabel("Date")
    ax.set_ylabel("Total Score")
    ax.set_title("Screening Score History")
    st.pyplot(fig)


# RESULTS PAGE

def results_page():
    st.subheader(t("risk_level"))

    result = st.session_state.get("pending_result", {})

    score = result.get("total_score", 0)
    risk = result.get("risk_level", "Unknown")
    confidence = result.get("confidence")
    child_id = result.get("child_id")

    answers_raw = result.get("answers")
    answers = json.loads(answers_raw) if answers_raw else None

    # SUMMARY

    if "Low" in risk:
        st.success(f"🟢 {risk}")
    elif "Medium" in risk:
        st.warning(f"🟡 {risk}")
    elif "High" in risk:
        st.error(f"🔴 {risk}")
    else:
        st.info(risk)

    st.markdown(f"### 📊 Total Score: **{score}**")

    if confidence is not None:
        st.markdown(f"### 🔍 Confidence: **{int(confidence * 100)}%**")

    st.markdown("### " + t("next_steps"))

    if "Low" in risk:
        st.info("Continue routine developmental monitoring.")
    elif "Medium" in risk:
        st.info("Consider consulting a pediatrician.")
    elif "High" in risk:
        st.info("Seek professional diagnostic support.")

    # COMBINED RISK COMPARISON (ONE CHART)

    previous_risk = None
    history = []

    if child_id:
        history = get_child_history(child_id)
        if len(history) >= 2:
            previous_risk = history[-2][1]

    st.markdown("## 📊 Risk Comparison")
    plot_combined_risk_chart(previous_risk, risk)

    # ANSWER BREAKDOWN

    st.markdown("## 📈 Answer Breakdown")

    if answers:
        plot_answers_bar(answers)
    else:
        st.info("Answer breakdown not available for this record.")

    # SCORE HISTORY

    if history and len(history) > 1:
        st.markdown("## 🕒 Screening History")
        plot_score_history(history)

    # SAVE RESULT

    if result.get("created_at") and child_id:
        if st.button(t("save")):
            save_result_to_db(result)
            st.success("Screening result saved successfully.")
            st.session_state.page = "parent"
            st.rerun()
