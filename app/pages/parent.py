import streamlit as st
from app.helpers import t
from app.db import get_conn
from app.pages.screening import screening_page

# DB HELPERS

def get_children(parent_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "SELECT id, name, age, gender FROM children WHERE parent_id=?",
        (parent_id,)
    )
    return c.fetchall()


def get_child_screenings(child_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        """
        SELECT id, total_score, risk_level, created_at
        FROM screenings
        WHERE child_id=?
        ORDER BY created_at DESC
        """,
        (child_id,)
    )
    return c.fetchall()


def get_screening_by_id(screening_id):
    """Fetch FULL screening record for results page"""
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        """
        SELECT child_id, answers, total_score, risk_level, created_at
        FROM screenings
        WHERE id=?
        """,
        (screening_id,)
    )
    row = c.fetchone()

    if not row:
        return None

    return {
        "child_id": row[0],
        "answers": row[1],
        "total_score": row[2],
        "risk_level": row[3],
        "created_at": row[4]
    }
 
# PARENT DASHBOARD

def parent_dashboard():
    st.title(t("welcome", username=st.session_state.user["username"]))

    tabs = st.tabs([
        "About",
        "Add Child",
        "Screening",
        "Child Records",
        "Settings"
    ])

    # ABOUT

    with tabs[0]:
        st.header("🧠 About Autism Spectrum Disorder")

        st.markdown("""
        **Autism Spectrum Disorder (ASD)**  is a condition related to brain development that 
        affects how people see others and socialize with them. This causes problems in communication 
        and getting along with others socially. The condition also includes limited and repeated 
        patterns of behavior. The term "spectrum" in autism spectrum disorder refers to the wide 
        range of symptoms and the severity of these symptoms.
        
        Autism spectrum disorder begins in early childhood. Over time, it can cause difficulty 
        functioning in society. For example, people with autism spectrum disorder may have problems 
        being social or when in school or at work. Often children show symptoms of autism within 
        the first year of life. A small number of children with the condition appear to develop as 
        expected in the first year. Then between 18 and 24 months of age, they may lose some skills 
        and develop autism symptoms. 

        There is no cure for autism spectrum disorder. But getting treatment early, during the 
        preschool years, can make a big difference in the lives of many children with the condition.           
                    """)

        st.subheader("🚩 Early Signs & Symptoms")
        st.markdown("""
        Some children show signs of autism spectrum disorder in early infancy, such as less eye contact, 
        not responding to their names or not being interested in caregivers. Other children may not develop 
        as expected for the first few months or years of life. Then they suddenly become withdrawn or aggressive 
        or lose the language skills they had before. Signs usually are seen by ages 2 to 3 years old. Some 
        people in the mild range on the autism spectrum may have more symptoms that aren't noticed early on. 
        They may not be diagnosed until middle to late childhood, when there is a greater need to communicate 
        and be social. Sometimes a diagnosis is made for the first time in adulthood, though symptoms were likely 
        present during childhood.
                    
        Each child with autism spectrum disorder is likely to have a unique pattern of behavior that depends on 
        whether symptoms are mild, moderate or severe.
                    
        Some children with autism spectrum disorder have trouble learning, and some have signs of lower than usual 
        intelligence. Other children with the condition have usual to high intelligence. These children learn quickly 
        but have trouble communicating, applying what they know in everyday life and adjusting to social situations. 
        Because each child can have a unique mix of symptoms, sometimes it can be hard to tell how severe the condition 
        is. It's generally based on how severe the symptoms are and how much those symptoms affect a child being able to 
        function.
                    """)

        st.subheader("Social communication and interaction")
        st.markdown("""
        People with autism spectrum disorder may have problems getting along with others and communicating. They may have 
        a mix of these and other symptoms:
                    
        - Don't respond to their name, or they don't seem to hear at times.
        - Don't want to be cuddled or held and prefer to play alone, retreating into their own worlds.
        - Have poor eye contact and have no expression on their faces.
        - Don't speak or have delayed speech or lose the ability to say words or sentences as they could before.
        - Can't start a conversation or keep one going, or only start one to make requests or label items.
        - Speak with an unusual tone or rhythm and may use a singsong voice or robotlike speech.
        - Repeat words or phrases word for word but don't know how to use them.
        - Don't seem to understand simple questions or directions.
        - Don't show emotions or feelings and don't seem to be aware of how others feel.
        - Don't point at or bring objects to share interest.
        - Are passive, aggressive or disruptive when interacting with others.
        - Have a hard time figuring out what it means when people have different looks on their faces, position their bodies 
            differently or speak in different tones of voice.
                    """)
        
        st.subheader("Social communication and interaction")
        st.markdown("""
        People with autism spectrum disorder may have limited, repetitive patterns of behavior, interests or activities, 
        including a mix of these and other signs:

        - Make the same movement over and over again, such as rocking, spinning or hand-flapping.
        - Do activities where they could hurt themselves, such as biting or head-banging.
        - Create specific routines or rituals and become upset at even small changes.
        - Aren't coordinated and may be clumsy, or they move in patterns that aren't usual, such as walking on toes.
        - Have unusual, stiff or exaggerated body language.
        - Are fascinated by details of an object, such as the spinning wheels of a toy car, but they don't know what the object 
        is for or how it works.
        - Are sensitive to light, sound or touch but may not be affected by pain or temperature.
        - Don't mimic others or take part in make-believe play.
        - Fixate on an object or activity with unusual intensity or focus.
        - Prefer specific foods, such as eating only a few foods or not wanting to eat foods with certain textures.
                    
        As they get older, some children with autism spectrum disorder interact more with others and show fewer disturbances in 
        behavior. Some, usually those with the least severe problems, eventually may lead typical or nearly typical lives. But 
        others continue to have trouble with language or social skills. And the teenage years can bring more behavioral and 
        emotional challenges.
                    """)

        st.subheader("🔍 When to see a doctor")
        st.markdown("""
        Babies develop at their own pace, and many don't follow exact timelines found in some parenting books. But children with 
        autism spectrum disorder usually show some signs of delayed development before they're 3 years old. Signs of autism spectrum 
        disorder often appear early in development when there are obvious delays in language skills and social interactions.

        If you're concerned about your child's development or think that your child may have autism spectrum disorder, talk with a healthcare 
        professional about your concerns. Your healthcare professional may recommend developmental tests to figure out if your child has delays 
        in learning, thinking, language or social skills that point to autism spectrum disorder or another type of developmental condition. 
        """)

        st.subheader("🛡️ Causes")
        st.markdown("""
        Autism spectrum disorder has no single known cause. Since the condition is complex and symptoms and severity vary, there could be many 
        causes. Both genetics and the environment may play a role.

        - ***Genetics.*** Several genes seem to be involved in autism spectrum disorder. For some children, autism spectrum disorder can be 
        related to a genetic condition, such as Rett syndrome or fragile X syndrome. For other children, genetic changes, also known as mutations, 
        may raise the risk of autism spectrum disorder. Still other genes may affect the way that the brain develops or brain cells communicate. 
        Or those genes may affect how severe symptoms are. While some genetic changes seem to be inherited, others aren't.
        - ***Environmental factors.*** Researchers are exploring whether factors such as viral infections, medicines, complications during 
        pregnancy or air pollutants play a role in causing autism spectrum disorder.
                    """)

        st.subheader("🛡️ Risk factors")
        st.markdown("""
        The number of children diagnosed with autism spectrum disorder is rising. It isn't clear whether this is due to better ways to diagnose and 
        report the condition, a real increase in the number of children with the condition, or both.
                    
        Autism spectrum disorder affects children of all races and nationalities. But certain factors raise a child's risk, including:
        
        - ***Your child's sex.*** Boys are about four times more likely to be diagnosed with autism spectrum disorder than girls are. While boys may get autism spectrum disorder more often than girls, it's possible that some girls aren't diagnosed.
        - ***Family history.*** Families who have one child with autism spectrum disorder have a higher risk of having another child with the condition. Sometimes parents or relatives of a child with autism spectrum disorder may have minor problems being social or communicating, or they may show certain behaviors typical of the condition.
        - ***Other conditions.*** Children with certain medical conditions have a higher risk of autism spectrum disorder or symptoms similar to autism. Examples include fragile X syndrome, an inherited condition that causes intellectual disability; tuberous sclerosis, a condition in which benign tumors develop in the brain; and Rett syndrome, a genetic condition that almost always occurs in girls and causes slowing of head growth, intellectual disability and loss of purposeful hand use.
        - ***Early birth.*** Babies born before 26 weeks of a parent's pregnancy may have a higher risk of autism spectrum disorder.
        - ***Parents' ages.*** There may be a connection between children born to older parents and autism spectrum disorder. But more research is needed to show this link.           
                    """)

        st.warning(
            "⚠️ Disclaimer: This application is a screening tool only and does not "
            "provide a medical diagnosis. Please consult a qualified healthcare "
            "professional for diagnosis and treatment."
        )


    # ADD CHILD

    with tabs[1]:
        with st.form("add_child_form"):
            name = st.text_input("Child Name")
            age = st.slider("Age", 1, 12, 2)
            gender = st.selectbox("Gender", ["Boy", "Girl", "Other"])

            if st.form_submit_button(t("save")):
                conn = get_conn()
                c = conn.cursor()
                c.execute(
                    "INSERT INTO children VALUES (NULL,?,?,?,?)",
                    (st.session_state.user["id"], name, age, gender)
                )
                conn.commit()
                st.success("Child added successfully!")
                st.rerun()


    # SCREENING

    with tabs[2]:
        screening_page()


    # CHILD RECORDS

    with tabs[3]:
        children = get_children(st.session_state.user["id"])

        if not children:
            st.info("No children added yet.")
        else:
            for ch in children:
                with st.expander(f"{ch[1]} ({ch[2]} yrs)"):
                    screenings = get_child_screenings(ch[0])

                    if screenings:
                        for s in screenings:
                            st.write(f"{s[3][:10]} — {s[2]} (Score: {s[1]})")

                            if st.button(t("view_result"), key=f"view_{s[0]}"):
                                full_result = get_screening_by_id(s[0])

                                if full_result:
                                    st.session_state.pending_result = full_result
                                    st.session_state.page = "results"
                                    st.rerun()
                                else:
                                    st.error("Unable to load screening details.")
                    else:
                        st.write("No screenings yet.")


    # SETTINGS

    with tabs[4]:
        st.subheader("Settings")

        lang_map = {"English": "en", "हिंदी": "hi"}
        choice = st.selectbox("Language", list(lang_map.keys()))

        st.subheader("🎨 Appearance")
        dark_mode = st.toggle("Enable Dark Mode")

        st.session_state.theme = "dark" if dark_mode else "light"

        if st.button("Save Preferences"):
            st.session_state.lang = lang_map[choice]
            st.success("Preferences updated.")
            st.rerun()

        if st.button(t("logout")):
            st.session_state.clear()
            st.session_state.page = "login"
            st.rerun()
