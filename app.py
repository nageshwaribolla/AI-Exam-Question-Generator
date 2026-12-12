
import json
import requests
import streamlit as st


st.set_page_config(
    page_title="QuizzLab | AI Exam Question Generator",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed",
)

API_URL = "http://127.0.0.1:8000"


st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Poppins', sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse at 5% 5%, #dceaff 0%, transparent 38%),
        radial-gradient(ellipse at 95% 15%, #f0ddff 0%, transparent 35%),
        linear-gradient(135deg, #f8fbff 0%, #eef5ff 48%, #fff7fc 100%);
    color: #102754;
}

#MainMenu, footer, header {
    visibility: hidden;
}

.block-container {
    max-width: 1250px;
    padding-top: 1.3rem;
    padding-bottom: 3rem;
}

.navbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 12px 20px;
    margin-bottom: 25px;
    background: rgba(255,255,255,0.78);
    border: 1px solid rgba(255,255,255,0.9);
    border-radius: 20px;
    box-shadow: 0 8px 30px rgba(50,80,150,0.07);
}

.brand {
    font-size: 29px;
    font-weight: 800;
    letter-spacing: -1px;
    color: #142b58;
}

.brand span {
    color: #6557ff;
}

.nav-label {
    color: #42618f;
    font-size: 15px;
}

.hero {
    position: relative;
    overflow: hidden;
    text-align: center;
    padding: 35px 15px 24px;
    border-radius: 28px;
    background:
        radial-gradient(circle at 85% 20%, #d9d0ff 0%, transparent 23%),
        radial-gradient(circle at 10% 85%, #c8e9ff 0%, transparent 25%),
        linear-gradient(125deg, #f5faff, #f1efff 55%, #fff4fa);
    border: 1px solid #ffffff;
}

.hero h1 {
    font-size: clamp(42px, 6vw, 70px);
    font-weight: 800;
    line-height: 1.2;
    margin: 0;
    color: #102754;
}

.gradient-text {
    background: linear-gradient(90deg, #2685ff, #7651ff, #d84fc5);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero h2 {
    font-size: clamp(23px, 3vw, 36px);
    color: #183764;
    margin-top: 12px;
    font-weight: 600;
}

.hero p {
    font-size: 17px;
    color: #58739d;
    line-height: 1.8;
}

.hero-art {
    font-size: 64px;
    margin: 8px 0;
    filter: drop-shadow(0 8px 15px #9cafff);
}

.section-title {
    text-align: center;
    font-size: 32px;
    font-weight: 800;
    color: #142e5c;
    margin: 30px 0 5px;
}

.section-subtitle {
    text-align: center;
    color: #6981a8;
    margin-bottom: 25px;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,0.88);
    border: 1px solid #e4eaff;
    border-radius: 22px;
    box-shadow: 0 15px 40px rgba(60,90,160,0.09);
}

div[data-testid="stTextInput"] label,
div[data-testid="stSelectbox"] label {
    color: #173361;
    font-weight: 600;
}

div[data-testid="stTextInput"] input,
div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    border-radius: 12px;
    border-color: #d8e4fb;
    background-color: #ffffff;
}

.stButton > button {
    background: linear-gradient(100deg, #477bff, #7955f5, #a14ee8);
    color: white;
    border: none;
    border-radius: 13px;
    padding: 13px 20px;
    min-height: 48px;
    font-weight: 600;
    box-shadow: 0 8px 20px rgba(103,86,245,0.24);
    transition: all 0.2s ease;
}

.stButton > button:hover {
    color: white;
    border: none;
    transform: translateY(-2px);
    box-shadow: 0 12px 25px rgba(103,86,245,0.34);
}

.feature-card {
    background: rgba(255,255,255,0.85);
    border: 1px solid #e8eaff;
    border-radius: 20px;
    text-align: center;
    padding: 24px 14px;
    min-height: 180px;
    box-shadow: 0 10px 25px rgba(60,90,160,0.06);
    margin-bottom: 10px;
}

.feature-icon {
    width: 65px;
    height: 65px;
    border-radius: 50%;
    display: inline-flex;
    justify-content: center;
    align-items: center;
    font-size: 30px;
    margin-bottom: 10px;
}

.feature-card h3 {
    color: #173361;
    font-size: 17px;
    margin: 5px 0;
}

.feature-card p {
    color: #6b80a4;
    font-size: 13px;
    line-height: 1.6;
}

.question-card {
    background: white;
    padding: 20px;
    border: 1px solid #e1e8ff;
    border-radius: 17px;
    margin: 12px 0;
    box-shadow: 0 6px 20px rgba(50,80,150,0.06);
}

.footer {
    text-align: center;
    color: #7184a6;
    padding: 30px 5px 10px;
    font-size: 13px;
}

@media (max-width: 700px) {
    .brand { font-size: 23px; }
    .hero { padding: 25px 10px; }
    .hero p { font-size: 14px; }
    .section-title { font-size: 25px; }
}
</style>
""", unsafe_allow_html=True)

# ---------------- NAVIGATION ----------------
if "page" not in st.session_state:
    st.session_state.page = "Home"

nav_left, nav_home, nav_about = st.columns([5, 1, 1])

with nav_left:
    st.markdown(
        '<div class="brand">🎓 Quizz<span>Lab</span></div>',
        unsafe_allow_html=True,
    )

with nav_home:
    if st.button("🏠 Home", use_container_width=True):
        st.session_state.page = "Home"

with nav_about:
    if st.button("ⓘ About", use_container_width=True):
        st.session_state.page = "About"

st.markdown("---")

# ---------------- ABOUT PAGE ----------------
if st.session_state.page == "About":
    st.markdown(
        '<div class="hero"><h1>About <span class="gradient-text">'
        'QuizzLab</span></h1><h2>Learn smarter with AI</h2>'
        '<p>Create practice questions from any topic and difficulty level.'
        '<br>QuizzLab uses an AI backend to generate multiple-choice quizzes.'
        '</p></div>',
        unsafe_allow_html=True,
    )
    st.markdown("### ✨ Our features")
    st.write("- Generate multiple-choice questions using AI.")
    st.write("- Choose Easy, Medium, or Hard difficulty.")
    st.write("- View options, correct answers, and explanations.")
    st.write("- Download your generated quiz as a JSON file.")

# ---------------- HOME PAGE ----------------
else:
    st.markdown("""
    <div class="hero">
        <div class="hero-art">🧠 ✨ 📝</div>
        <h1>Quizz<span class="gradient-text">Lab</span></h1>
        <h2>AI Exam Question Generator</h2>
        <p>Enter a topic, choose a difficulty level and generate your quiz instantly<br>
        with the power of Artificial Intelligence.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ---------------- QUIZ FORM ----------------
    with st.container(border=True):
        st.markdown("### 🚀 Create Your Quiz")

        topic_col, difficulty_col = st.columns([1.2, 1])

        with topic_col:
            topic = st.text_input(
                "Topic",
                placeholder="e.g. Python Programming",
                key="topic_input",
            )

        with difficulty_col:
            difficulty = st.selectbox(
                "Difficulty Level",
                ["Easy", "Medium", "Hard"],
                index=0,
            )

        generate_col, info_col = st.columns([1, 1])

        with generate_col:
            generate = st.button(
                "✨ Generate Quiz",
                use_container_width=True,
                type="primary",
            )

        with info_col:
            st.caption("📚 Your quiz contains 10 multiple-choice questions.")

    # ---------------- GENERATE QUIZ ----------------
    if generate:
        if not topic.strip():
            st.warning("Please enter a topic before generating your quiz.")

        else:
            with st.spinner("✨ AI is preparing your quiz. Please wait..."):
                try:
                    response = requests.post(
                        f"{API_URL}/generate",
                        json={
                            "topic": topic.strip(),
                            "difficulty": difficulty,
                            "number_of_questions": 10,
                        },
                        timeout=120,
                    )

                    if response.ok:
                        data = response.json()
                        st.session_state.quiz_data = data
                        st.session_state.quiz_topic = topic.strip()
                    else:
                        try:
                            error_data = response.json()
                            error_message = error_data.get(
                                "detail", response.text
                            )
                        except ValueError:
                            error_message = response.text

                        st.error(f"Backend error: {error_message}")

                except requests.exceptions.ConnectionError:
                    st.error(
                        "Cannot connect to the backend. "
                        "Start FastAPI on port 8000 first."
                    )

                except requests.exceptions.Timeout:
                    st.error(
                        "The request timed out. Please try again."
                    )

                except requests.exceptions.RequestException as error:
                    st.error(f"Request failed: {error}")

    # ---------------- DISPLAY QUIZ ----------------
    if st.session_state.get("quiz_data"):
        data = st.session_state.quiz_data
        questions = data.get("questions", [])

        st.markdown(
            '<div class="section-title">🎯 Your Generated Quiz</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            f'<p class="section-subtitle">Topic: '
            f'{st.session_state.get("quiz_topic", "")} · '
            f'{len(questions)} questions</p>',
            unsafe_allow_html=True,
        )

        with st.expander("📋 View all questions and answers", expanded=True):
            for index, question in enumerate(questions, start=1):
                st.markdown(
                    f'<div class="question-card"><b>Question {index}:</b> '
                    f'{question.get("question", "Question unavailable")}'
                    f'</div>',
                    unsafe_allow_html=True,
                )

                options = question.get("options", {})

                if isinstance(options, dict):
                    for key in ["A", "B", "C", "D"]:
                        if key in options:
                            st.write(f"**{key}.** {options[key]}")
                elif isinstance(options, list):
                    for option in options:
                        st.write(f"• {option}")

                answer = question.get("answer", "")
                explanation = question.get("explanation", "")

                with st.expander(f"Show answer for Question {index}"):
                    st.success(f"Correct answer: {answer}")
                    if explanation:
                        st.write(f"Explanation: {explanation}")

                st.markdown("---")

        quiz_json = json.dumps(data, indent=2, ensure_ascii=False)

        st.download_button(
            label="⬇️ Download Quiz (JSON)",
            data=quiz_json,
            file_name="quizzlab_quiz.json",
            mime="application/json",
            use_container_width=True,
        )

    # ---------------- FEATURES ----------------
    st.markdown(
        '<div class="section-title">Why Choose QuizzLab?</div>'
        '<div class="section-subtitle">Smart. Simple. Effective.</div>',
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)

    features = [
        ("⚡", "#e5ddff", "Instant Generation",
         "Generate questions quickly with AI."),
        ("🎯", "#d9efff", "Custom Topics",
         "Practice any subject or topic."),
        ("📊", "#d8fbe7", "Multiple Difficulties",
         "Choose Easy, Medium or Hard."),
        ("🧠", "#ffe0f0", "Learn Smarter",
         "Review answers and explanations."),
    ]

    for col, feature in zip([c1, c2, c3, c4], features):
        icon, color, title, description = feature
        with col:
            st.markdown(
                f'<div class="feature-card">'
                f'<div class="feature-icon" style="background:{color}">'
                f'{icon}</div><h3>{title}</h3>'
                f'<p>{description}</p></div>',
                unsafe_allow_html=True,
            )

    # ---------------- TIPS ----------------
    st.markdown("<br>", unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown("### 💡 Tips for better quizzes")
        st.write("• Be specific with your topic for better questions.")
        st.write("• Choose a difficulty based on your knowledge level.")
        st.write("• Read the explanations to understand each answer.")

# ---------------- FOOTER ----------------
st.markdown("""
<div class="footer">
    🎓 QuizzLab · AI Exam Question Generator<br>
    Learn more. Practice better. Achieve more.
</div>
""", unsafe_allow_html=True)
