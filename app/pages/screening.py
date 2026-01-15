import streamlit as st
import json
from datetime import datetime

from app.db import get_conn
from app.helpers import t
from app.ml import predict_autism

# DB HELPERS

def get_children(parent_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "SELECT id, name, age, gender FROM children WHERE parent_id=?",
        (parent_id,)
    )
    return [
        {"id": r[0], "name": r[1], "age": r[2], "gender": r[3]}
        for r in c.fetchall()
    ]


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

# VALIDATION (CRITICAL FIX)

def validate_questions(questions):
    """
    Ensures options and score_mapping keys MATCH EXACTLY.
    Prevents silent Streamlit failures.
    """
    for q in questions:
        options = set(q["options"])
        scores = set(q["scores"].keys())

        if options != scores:
            return False, q["id"], options, scores

    return True, None, None, None

# DRAFT STORAGE (AUTOSAVE)

def init_draft_table():
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS screening_drafts (
            child_id INTEGER PRIMARY KEY,
            answers TEXT,
            q_index INTEGER
        )
    """)
    conn.commit()


def save_draft(child_id, answers, q_index):
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        INSERT OR REPLACE INTO screening_drafts
        VALUES (?,?,?)
    """, (child_id, json.dumps(answers), q_index))
    conn.commit()


def load_draft(child_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "SELECT answers, q_index FROM screening_drafts WHERE child_id=?",
        (child_id,)
    )
    row = c.fetchone()
    if row:
        return json.loads(row[0]), row[1]
    return None, None


def clear_draft(child_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "DELETE FROM screening_drafts WHERE child_id=?",
        (child_id,)
    )
    conn.commit()

# SCREENING ENTRY PAGE

def screening_page():
    st.subheader(t("screening"))

    init_draft_table()

    children = get_children(st.session_state.user["id"])

    if not children:
        st.warning("No children added yet.")
        return

    child = st.selectbox(
        "Select Child",
        children,
        format_func=lambda x: f"{x['name']} ({x['age']} yrs)"
    )

    draft_answers, draft_index = load_draft(child["id"])

    if draft_answers:
        st.info("⚠️ Incomplete screening found. You can resume it.")

    if st.button(t("begin")):
        questions = get_questions()

        #  VALIDATION (IMPORTANT) 
        valid, qid, options, scores = validate_questions(questions)

        if not valid:
            st.error(
                f"""
❌ **Question Configuration Error**

Question ID: **{qid}**

Options:
{list(options)}

Score Mapping Keys:
{list(scores)}

👉 Options and score mapping keys must match **exactly**.
Please ask admin to fix this question.
"""
            )
            return

        st.session_state.screen_child = child
        st.session_state.answers = draft_answers or {}
        st.session_state.q_index = draft_index or 0
        st.session_state.page = "screening_flow"
        st.rerun()

# QUESTION FLOW

def screening_flow():
    questions = get_questions()
    idx = st.session_state.q_index
    child = st.session_state.screen_child

    # PROGRESS BAR 
    progress = (idx + 1) / len(questions)
    st.progress(progress)

    q = questions[idx]

    st.markdown(f"### Question {idx + 1} / {len(questions)}")
    st.write(q["text"])

    selected = st.radio(
        "Select one:",
        q["options"],
        key=f"q_{q['id']}"
    )

    # SAFE SCORING
    score = q["scores"].get(selected)

    if score is None:
        st.error(
            f"Invalid scoring for option '{selected}'. Please contact admin."
        )
        return

    st.session_state.answers[q["id"]] = score

    # AUTOSAVE
    save_draft(
        child_id=child["id"],
        answers=st.session_state.answers,
        q_index=idx
    )

    col1, col2 = st.columns(2)

    with col1:
        if st.button(t("back")) and idx > 0:
            st.session_state.q_index -= 1
            st.rerun()

    with col2:
        if st.button("Next" if idx < len(questions) - 1 else "Submit"):
            if idx < len(questions) - 1:
                st.session_state.q_index += 1
            else:
                finalize_screening()
            st.rerun()

# FINALIZE SCREENING

def finalize_screening():
    child = st.session_state.screen_child
    answers = st.session_state.answers

    total_score = sum(answers.values())

    gender_map = {"Boy": 1, "Girl": 2, "Other": 3}
    gender_val = gender_map.get(child["gender"], 3)

    input_row = {
        **{f"A{i}_Score": answers.get(i, 0) for i in range(1, 11)},
        "age": child["age"],
        "gender": gender_val,
        "autism": 1,
        "year": datetime.now().year,
        "id": child["id"]
    }

    risk, confidence = predict_autism(input_row)

    st.session_state.pending_result = {
        "child_id": child["id"],
        "answers": json.dumps(answers),
        "total_score": total_score,
        "risk_level": risk,
        "confidence": confidence,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    clear_draft(child["id"])

    st.session_state.page = "results"
