import streamlit as st
from groq import Groq
import os
# ==========================================
# GROQ SETUP
# ==========================================
API_KEY=os.getenv("API_KEY")

client = Groq(api_key=os.getenv(""))
MODEL = "openai/gpt-oss-120b"

# ==========================================
# PAGE CONFIG
# ==========================================

st.set_page_config(
    page_title="AI Interview Assistant",
    page_icon="",
    layout="centered"
)

# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "started": False,
    "user_data": {},
    "question": "",
    "question_generated": False,
    "question_number": 1,
    "total_questions": 10,
    "history": [],
    "scores": [],
    "feedbacks": [],
    "interview_complete": False,

    "latest_feedback": "",
    "latest_score": 0,
    "evaluated": False,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ==========================================
# RESET INTERVIEW
# ==========================================

def reset_interview():

    st.session_state.started = False
    st.session_state.user_data = {}
    st.session_state.question = ""
    st.session_state.question_generated = False
    st.session_state.question_number = 1
    st.session_state.history = []
    st.session_state.scores = []
    st.session_state.feedbacks = []
    st.session_state.interview_complete = False

# ==========================================
# SETUP PAGE
# ==========================================

def setup_page():

    st.title(" AI Interview Assistant")

    st.markdown("""
Welcome to the AI Interview Assistant.

This application conducts a professional interview based on:

- Your job role
- Your experience
- Your responses

The interview consists of **10 AI-generated questions** followed by a detailed evaluation.
""")

    st.divider()

    with st.form("candidate_form"):

        name = st.text_input("👤 Full Name")

        role = st.text_input(
            " Job Role",
            placeholder="Example: Python Developer"
        )

        experience = st.selectbox(
            "Experience",
            [
                "Fresher",
                "0-1 Years",
                "1-3 Years",
                "3-5 Years",
                "5+ Years"
            ]
        )

        resume = st.file_uploader(
            " Upload Resume (Optional)",
            type=["pdf", "docx"]
        )

        submitted = st.form_submit_button("🚀 Start Interview")

    if submitted:

        if not name.strip():

            st.error("Please enter your name.")
            return

        if not role.strip():

            st.error("Please enter the job role.")
            return

        st.session_state.user_data = {
            "name": name,
            "role": role,
            "experience": experience,
            "resume": resume.name if resume else None
        }

        st.session_state.started = True
        st.rerun()

# ==========================================
# APP ENTRY
# ==========================================

if not st.session_state.started:
    setup_page()


# ==========================================
# INTERVIEW PAGE
# ==========================================

def interview_page():

    data = st.session_state.user_data

    st.title(" AI Interview")

    st.success(f"Welcome, **{data['name']}**!")

    col1, col2 = st.columns(2)

    with col1:
        st.info(f" **Role:** {data['role']}")

    with col2:
        st.info(f" **Experience:** {data['experience']}")

    if data["resume"]:
        st.success(f" Resume Uploaded: {data['resume']}")
    else:
        st.warning(" No Resume Uploaded")

    st.divider()

    # ==========================================
    # PROGRESS BAR
    # ==========================================

    progress = (st.session_state.question_number - 1) / st.session_state.total_questions

    st.progress(progress)

    st.write(
        f"### Question {st.session_state.question_number} of {st.session_state.total_questions}"
    )

    st.divider()

    # ==========================================
    # AI INTRODUCTION
    # ==========================================

    if st.session_state.question_number == 1:

        st.info(f"""
Hello **{data['name']}** 

Welcome to your AI interview for the **{data['role']}** position.

I will ask you **{st.session_state.total_questions} interview questions**.

The difficulty will gradually increase based on your experience.

Please answer each question clearly and professionally.

Good luck! 🍀
""")

    # ==========================================
    # GENERATE QUESTION
    # ==========================================

    if not st.session_state.question_generated:

        with st.spinner("Preparing your next interview question..."):

            response = client.chat.completions.create(

                model=MODEL,

                messages=[

                    {
                        "role": "system",

                        "content": """
You are a senior technical interviewer.

Conduct a realistic interview.

Rules:

- Ask ONLY ONE interview question.

- No greetings.

- No explanations.

- Do not number the question.

- Keep the question under 70 words.

- Do not repeat previous questions.

- Increase difficulty gradually.

- Focus on technical knowledge, problem solving,
projects and practical situations.

Only output the question.
"""
                    },

                    {
                        "role": "user",

                        "content": f"""
Candidate Name:
{data['name']}

Job Role:
{data['role']}

Experience:
{data['experience']}

Questions already asked:

{st.session_state.history}

Generate Question Number:
{st.session_state.question_number}
"""
                    }

                ]

            )

            question = response.choices[0].message.content.strip()

            st.session_state.question = question

            st.session_state.history.append(question)

            st.session_state.question_generated = True

    # ==========================================
    # SHOW QUESTION
    # ==========================================

    st.subheader(" Interview Question")

    st.info(st.session_state.question)

    st.divider()

    # ==========================================
    # ANSWER BOX
    # ==========================================

    answer = st.text_area(

        " Your Answer",

        height=220,

        placeholder="Write your answer here..."
    )

    # ==========================================
    # BUTTONS
    # ==========================================

    col1, col2 = st.columns(2)

    with col1:

        evaluate = st.button(
            " Evaluate Answer",
            use_container_width=True
        )

    with col2:

        restart = st.button(
            " Restart Interview",
            use_container_width=True
        )

    if restart:

        reset_interview()

        st.rerun()

    # ==========================================
    # SAVE ANSWER TEMPORARILY
    # ==========================================

    if evaluate:

      if answer.strip() == "":
        st.warning("Please enter your answer before evaluation.")
        st.stop()

      with st.spinner("AI Interviewer is evaluating your answer..."):

        evaluation = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": """
You are a STRICT Senior Technical Interviewer.

Evaluate ONLY the candidate's answer.

Scoring Rules:

10/10 = perfect correct answer  
8-9/10 = mostly correct  
4-7/10 = partially correct  
1-3/10 = mostly incorrect  
0/10 = gibberish, random text, keyboard mashing,unrelated or empty answer  

IMPORTANT:
- If the answer is like "asdfgh", "qwerty", "ufhoawefiro", assign 0/10.
- Never reward meaningless text.
- Never assume meaning.
- Be strict like a real interviewer.

Return EXACT format:

## Overall Score
X/10

## Technical Knowledge
...

## Communication
...

## Strengths
- point 1
- point 2

## Areas for Improvement
- point 1
- point 2

## Ideal Answer
Write a perfect answer (100–150 words).
"""
                },
                {
                    "role": "user",
                    "content": f"""
Role:
{data['role']}

Experience:
{data['experience']}

Interview Question:
{st.session_state.question}

Candidate Answer:
{answer}
"""
                }
            ]
        )

        feedback = evaluation.choices[0].message.content
        st.session_state.latest_feedback = feedback
        st.session_state.evaluated = True
        import re

        score = 0

        match = re.search(r'(\d+(\.\d+)?)\s*/\s*10', feedback)

        if match:
            score = float(match.group(1))
            st.session_state.latest_score = score

        if len(st.session_state.scores) < st.session_state.question_number:
            st.session_state.feedbacks.append(feedback)
            st.session_state.scores.append(score)

    if st.session_state.evaluated:

         st.divider()
         st.subheader(" AI Evaluation")
         st.markdown(st.session_state.latest_feedback)

         col1, col2 = st.columns(2)

         with col1:

            if st.session_state.question_number < st.session_state.total_questions:

                 if st.button("➡ Next Question", use_container_width=True):

                  st.session_state.question_number += 1
                  st.session_state.question = ""
                  st.session_state.question_generated = False
                  st.session_state.evaluated = False
                  st.session_state.latest_feedback = ""
                  st.session_state.latest_score = ""

                  st.rerun()

            else:

                 if st.button(" Finish Interview", use_container_width=True):

                  st.session_state.interview_complete = True
                  st.rerun()

         with col2:

            if st.button(" End Interview", use_container_width=True):

               st.session_state.interview_complete = True
               st.rerun()

# ==========================================
# APP FLOW
# ==========================================

if st.session_state.started:
    interview_page()

# FINAL INTERVIEW REPORT
# ==========================================

if st.session_state.interview_complete:

    st.title(" Interview Completed")


    scores = st.session_state.scores

    average_score = (
        sum(scores) / len(scores)
        if len(scores) > 0 else 0
    )

    st.divider()

    st.metric(
        " Overall Interview Score",
        f"{average_score:.1f}/10"
    )

    st.progress(min(average_score / 10, 1))

    st.divider()

    # ==========================================
    # AI FINAL SUMMARY
    # ==========================================

    with st.spinner("Preparing your final interview report..."):

        report = client.chat.completions.create(

            model=MODEL,

            messages=[

                {
                    "role": "system",

                    "content": """
You are a Senior Hiring Manager.

Based on all interview feedback, prepare a professional report.

Return the report in this format.

# Overall Performance

A short summary.

# Technical Skills

...

# Communication Skills

...

# Strengths

- Point 1
- Point 2
- Point 3

# Areas for Improvement

- Point 1
- Point 2
- Point 3

# Hiring Recommendation

Choose ONLY ONE:

Hire

Consider

Needs Improvement

Explain your decision briefly.
"""
                },

                {
    "role": "user",

    "content": f"""
Candidate Name:
{st.session_state.user_data['name']}

Job Role:
{st.session_state.user_data['role']}

Experience:
{st.session_state.user_data['experience']}

Average Interview Score:
{average_score:.1f}/10

Generate a professional final interview report based on this information.

Include:

1. Overall Performance
2. Technical Skills
3. Communication Skills
4. Strengths
5. Areas for Improvement
6. Hiring Recommendation (Hire / Consider / Needs Improvement)
7. Learning Suggestions

Keep the report concise (around 250 words).
"""
}

            ]

        )

    st.subheader(" Final Interview Report")

    st.markdown(report.choices[0].message.content)

    st.divider()

    # ==========================================
    # QUESTION HISTORY
    # ==========================================

    with st.expander(" Questions Asked During Interview"):

        for i, q in enumerate(st.session_state.history, start=1):

            st.markdown(f"**Question {i}**")

            st.info(q)

    st.divider()

    # ==========================================
    # SCORE HISTORY
    # ==========================================

    if len(scores):

        st.subheader(" Scores Per Question")

        for i, score in enumerate(scores, start=1):

            st.write(f"Question {i}: **{score}/10**")

    st.divider()

    # ==========================================
    # RESTART
    # ==========================================

    if st.button(" Start New Interview", use_container_width=True):

        reset_interview()

        st.rerun()