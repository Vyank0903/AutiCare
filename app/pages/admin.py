import streamlit as st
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
        ["Parents", "Children", "Screenings", "Questions", "Settings"]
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
