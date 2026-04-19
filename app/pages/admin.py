import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import json
from app.db import get_conn

# QUESTION DB HELPERS 
def get_questions():
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        SELECT id, question_text, options, score_mapping
        FROM questions
        ORDER BY id ASC
    """)
    rows = c.fetchall()

    return [
        {
            "id": r[0],
            "text": r[1],
            "options": json.loads(r[2]),
            "scores": json.loads(r[3])
        }
        for r in rows
    ]


def update_question(qid, text, options, scores):
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        UPDATE questions
        SET question_text=?, options=?, score_mapping=?
        WHERE id=?
    """, (
        text,
        json.dumps(options),
        json.dumps(scores),
        qid
    ))
    conn.commit()


def add_question(text, options, scores):
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        INSERT INTO questions (question_text, options, score_mapping)
        VALUES (?,?,?)
    """, (
        text,
        json.dumps(options),
        json.dumps(scores)
    ))
    conn.commit()


def delete_question(qid):
    conn = get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM questions WHERE id=?", (qid,))
    conn.commit()

# ADMIN DASHBOARD

def admin_dashboard():
    st.title("🛠️ Admin Dashboard")

    menu = st.sidebar.radio(
        "Admin Menu",
        ["Parents", "Children", "Screenings","Dashboard Analytics", "Questions", "Settings"]
    )

    conn = get_conn()
    c = conn.cursor()

    # 👨‍👩‍👧 PARENT

    if menu == "Parents":
        st.subheader("All Parents")

        c.execute("""
            SELECT id, username
            FROM users
            WHERE role='parent'
        """)
        parents = c.fetchall()

        df = pd.DataFrame(
            parents,
            columns=["Parent ID", "Username / Email"]
        )
        st.dataframe(df, use_container_width=True)

    # 👶 Children

    elif menu == "Children":
        st.subheader("All Children")

        c.execute("""
            SELECT 
                c.id,
                c.name,
                c.age,
                c.gender,
                u.username
            FROM children c
            JOIN users u ON c.parent_id = u.id
        """)
        children = c.fetchall()

        df = pd.DataFrame(
            children,
            columns=[
                "Child ID",
                "Name",
                "Age",
                "Gender",
                "Parent Username / Email"
            ]
        )
        st.dataframe(df, use_container_width=True)

    # 📊 SCREENING

    elif menu == "Screenings":
        st.subheader("All Screenings")

        c.execute("""
            SELECT
                s.id,
                c.name,
                s.total_score,
                s.risk_level,
                s.created_at
            FROM screenings s
            JOIN children c ON s.child_id = c.id
            ORDER BY s.created_at DESC
        """)
        screenings = c.fetchall()

        df = pd.DataFrame(
            screenings,
            columns=[
                "Screening ID",
                "Child Name",
                "Score",
                "Risk Level",
                "Date"
            ]
        )
        st.dataframe(df, use_container_width=True)

    elif menu == "Dashboard Analytics":
        st.subheader("📊 System Analytics Dashboard")

        # Fetch Data
        c.execute("SELECT age, gender FROM children")
        children_data = c.fetchall()

        c.execute("SELECT risk_level, created_at FROM screenings")
        screening_data = c.fetchall()

        if not children_data:
            st.warning("No data available yet.")
            return

        # Convert to DataFrames
        df_children = pd.DataFrame(children_data, columns=["Age", "Gender"])
        df_screenings = pd.DataFrame(screening_data, columns=["Risk Level", "Date"])

        # 📌 1. TOTAL STATS
        st.markdown("### 📌 Overview")

        col1, col2 = st.columns(2)
        col1.metric("Total Children", len(df_children))
        col2.metric("Total Screenings", len(df_screenings))

        # 📌 2. GENDER DISTRIBUTION
        st.markdown("### 👶 Gender Distribution")

        gender_counts = df_children["Gender"].value_counts()

        fig1, ax1 = plt.subplots()
        ax1.pie(gender_counts, labels=gender_counts.index, autopct='%1.1f%%')
        ax1.set_title("Gender Distribution")
        st.pyplot(fig1)

        # 📌 3. AGE DISTRIBUTION
        st.markdown("### 🎂 Age Distribution")

        fig2, ax2 = plt.subplots()
        ax2.hist(df_children["Age"], bins=10)
        ax2.set_title("Age Distribution")
        ax2.set_xlabel("Age")
        ax2.set_ylabel("Count")
        st.pyplot(fig2)

        # 📌 4. RISK LEVEL DISTRIBUTION
        if not df_screenings.empty:
            st.markdown("### 🚨 Risk Level Distribution")

            risk_counts = df_screenings["Risk Level"].value_counts()

            fig3, ax3 = plt.subplots()
            ax3.pie(risk_counts, labels=risk_counts.index, autopct='%1.1f%%')
            ax3.set_title("Risk Levels")
            st.pyplot(fig3)

        # 📌 5. SCREENING TREND
        if not df_screenings.empty:
            st.markdown("### 📈 Screening Trend Over Time")

            df_screenings["Date"] = pd.to_datetime(df_screenings["Date"])

            trend = df_screenings.groupby(df_screenings["Date"].dt.date).size()

            fig4, ax4 = plt.subplots()
            ax4.plot(trend.index, trend.values, marker='o')
            ax4.set_title("Screenings Over Time")
            ax4.set_xlabel("Date")
            ax4.set_ylabel("Number of Screenings")
            st.pyplot(fig4)

    # 📝 QUESTIONS (EDIT / ADD / DELETE

    elif menu == "Questions":
        st.subheader("📝 Manage Screening Questions")

        questions = get_questions()

        if not questions:
            st.info("No questions found.")

        for q in questions:
            with st.expander(f"Q{q['id']}"):
                with st.form(f"edit_q_{q['id']}"):
                    text = st.text_area(
                        "Question Text",
                        q["text"]
                    )

                    options_raw = st.text_input(
                        "Options (comma separated)",
                        ", ".join(q["options"])
                    )

                    scores_raw = st.text_area(
                        "Score Mapping (JSON)",
                        json.dumps(q["scores"], indent=2)
                    )

                    col1, col2 = st.columns(2)

                    with col1:
                        if st.form_submit_button("💾 Save Changes"):
                            try:
                                options = [
                                    o.strip()
                                    for o in options_raw.split(",")
                                ]
                                scores = json.loads(scores_raw)

                                update_question(
                                    q["id"],
                                    text,
                                    options,
                                    scores
                                )
                                st.success("Question updated.")
                                st.rerun()
                            except:
                                st.error("Invalid options or score mapping.")

                    with col2:
                        if st.form_submit_button("🗑️ Delete Question"):
                            delete_question(q["id"])
                            st.success("Question deleted.")
                            st.rerun()

        st.markdown("---")
        st.subheader("➕ Add New Question")

        with st.form("add_question_form"):
            new_text = st.text_area("Question Text")

            new_options = st.text_input(
                "Options (comma separated)",
                "Yes, No"
            )

            new_scores = st.text_area(
                "Score Mapping (JSON)",
                '{ "Yes": 0, "No": 1 }'
            )

            if st.form_submit_button("Add Question"):
                try:
                    options = [
                        o.strip()
                        for o in new_options.split(",")
                    ]
                    scores = json.loads(new_scores)

                    add_question(
                        new_text,
                        options,
                        scores
                    )
                    st.success("New question added.")
                    st.rerun()
                except:
                    st.error("Invalid input format.")

    # ⚙️ SETTINGS (LANGUAGE + LOGOUT

    elif menu == "Settings":
        st.subheader("⚙️ Admin Settings")

        # LANGUAGE 
        st.markdown("### 🌐 Language")

        lang_map = {"English": "en", "हिंदी": "hi"}
        current_lang = st.session_state.get("lang", "en")

        selected_lang = st.selectbox(
            "Select Language",
            list(lang_map.keys()),
            index=list(lang_map.values()).index(current_lang)
        )

        if st.button("💾 Save Language"):
            st.session_state.lang = lang_map[selected_lang]
            st.success("Language updated.")
            st.rerun()

        st.markdown("---")

        # LOGOUT 
        if st.button("🚪 Logout"):
            st.session_state.clear()
            st.session_state.page = "login"
            st.rerun()

        st.markdown("---")

        # SYSTEM INFO
        st.markdown("### ℹ️ System Information")

        st.code(
            f"""
App Name   : AutiCare
Role       : Admin
User       : {st.session_state.user["username"]}
Language   : {st.session_state.get("lang", "en")}
            """,
            language="text"
        )
