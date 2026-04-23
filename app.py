from database import init_db, add_recipe, get_recipes
import streamlit as st

init_db()

import sqlite3

import hashlib

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password, hashed):
    return hash_password(password) == hashed

# =========================
# CONFIG
# =========================
st.set_page_config(
    page_title="Recipe SaaS",
    page_icon="🍳",
    layout="centered"
)

st.markdown("""
<style>

/* App background */
.main {
    background-color: #f6f7fb;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #ffffff;
    border-right: 1px solid #eee;
}

/* Headings */
h1 {
    font-size: 2.2rem;
    font-weight: 700;
}

h2 {
    font-weight: 600;
    margin-top: 1rem;
}

/* Cards (premium look) */
.recipe-card {
    background: white;
    padding: 20px;
    border-radius: 18px;
    border: 1px solid #eee;
    box-shadow: 0 4px 18px rgba(0,0,0,0.06);
    margin-bottom: 14px;
    transition: 0.2s ease;
}

.recipe-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 22px rgba(0,0,0,0.08);
}

/* Buttons */
.stButton>button {
    border-radius: 12px;
    padding: 0.55rem 1.2rem;
    font-weight: 500;
}

/* Input fields */
.stTextInput>div>div>input {
    border-radius: 10px;
}

/* Section spacing */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

</style>
""", unsafe_allow_html=True)

# =========================
# SESSION STATE
# =========================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "current_user" not in st.session_state:
    st.session_state.current_user = None

if "history" not in st.session_state:
    st.session_state.history = []

# =========================
# LOGIN PAGE
# =========================
def landing_page():

    st.markdown("""
    <style>
    .hero {
        text-align: center;
        padding: 60px 20px;
    }

    .title {
        font-size: 3rem;
        font-weight: 700;
    }

    .subtitle {
        font-size: 1.2rem;
        color: gray;
        margin-top: -10px;
    }

    .feature {
        background: white;
        padding: 20px;
        border-radius: 16px;
        border: 1px solid #eee;
        margin-bottom: 10px;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("<div class='hero'>", unsafe_allow_html=True)

    st.markdown("<div class='title'>🍳 FitMeal AI</div>", unsafe_allow_html=True)

    st.markdown("""
    <div class='subtitle'>
    Your AI fitness nutrition coach that builds personalized meal plans in seconds
    </div>
    """, unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("### 🚀 What you get")

    st.markdown("""
    <div class='feature'>💪 Personalized meals based on your fitness goals</div>
    <div class='feature'>🥗 AI-generated recipes from your ingredients</div>
    <div class='feature'>📊 Macro & nutrition guidance (Pro)</div>
    <div class='feature'>📅 Weekly meal planning (Pro)</div>
    """, unsafe_allow_html=True)

    if st.button("🚀 Get Started"):
        st.session_state.show_app = True

        if "show_app" not in st.session_state:
            st.session_state.show_app = False

        if not st.session_state.show_app:
            landing_page()
        else:
            if not st.session_state.logged_in:
                login_page()
            else:
                app_page()

def login_page():

    st.title("🔐 Recipe SaaS Login")

    tab1, tab2 = st.tabs(["Login", "Sign Up"])


    # ---------------- LOGIN ----------------
    with tab1:
        username = st.text_input("Username", key="login_user")
        password = st.text_input("Password", type="password", key="login_pass")

        if st.button("Login"):
            conn = sqlite3.connect("app.db")
            c = conn.cursor()

            c.execute(
                "SELECT password FROM users WHERE username=?",
                (username,)
            )

            result = c.fetchone()
            conn.close()

            if result is None:
                st.error("User not found")
            else:
                stored_hash = result[0]

                if verify_password(password, stored_hash):
                    st.session_state.logged_in = True
                    st.session_state.current_user = username
                    st.rerun()
                else:
                    st.error("Invalid credentials")

    # ---------------- SIGN UP ----------------
    with tab2:
        new_user = st.text_input("Create username", key="signup_user")
        new_pass = st.text_input("Create password", type="password", key="signup_pass")

        if st.button("Sign Up"):
            conn = sqlite3.connect("app.db")
            c = conn.cursor()

            try:
                hashed_pw = hash_password(new_pass)

                c.execute(
                    "INSERT INTO users (username, password) VALUES (?, ?)",
                    (new_user, hashed_pw)
                )

                conn.commit()
                st.success("Account created! Now login.")

            except:
                st.error("User already exists")

            conn.close()

# =========================
# LOGOUT
# =========================
def logout():
    st.session_state.logged_in = False
    st.session_state.current_user = None
    st.session_state.history = []
    st.rerun()

# =========================
# APP PAGE
# =========================
def app_page():

    st.sidebar.title("🍳 FitMeal AI")
    st.sidebar.caption("AI-powered fitness nutrition")

    st.sidebar.markdown("---")

    page = st.sidebar.radio(
        "Navigation",
        ["🏠 Dashboard", "📜 History"]
    )

    st.sidebar.markdown("---")
    st.sidebar.caption(f"Logged in as: {st.session_state.current_user}")

    # ================= DASHBOARD =================
    
    if page == "Dashboard":

        st.title("🏋️ Fitness Dashboard")
        st.caption("Generate personalized meals based on your goal and ingredients")
        st.caption("Used by fitness enthusiasts and beginners worldwide")
        
        goal = st.selectbox("🎯 Your Goal", ["Lose Weight", "Gain Muscle", "Maintain"])

        ingredients = st.text_input("🥕 Ingredients (comma separated)")
        generate = st.button("Generate AI Recipe")

        if generate and ingredients:

            if goal == "Lose Weight":
                title = "🥗 Low-Calorie Meal"
                steps = [
                    "Use lean ingredients",
                    "Cook with minimal oil",
                    "Focus on vegetables and protein"
                ]

            elif goal == "Gain Muscle":
                title = "💪 High-Protein Meal"
                steps = [
                    "Use protein-rich foods",
                    "Include carbs for energy",
                    "Cook and serve balanced portions"
                ]

            else:
                title = "🍲 Balanced Meal"
                steps = [
                    "Mix protein, carbs, and fats",
                    "Cook evenly",
                    "Serve balanced meal"
                ]

            add_recipe(
                st.session_state.current_user,
                title,
                f"{ingredients} | Goal: {goal}"
            )

            st.success("Fitness recipe created!")

        st.subheader("Latest Recipe")

        rows = get_recipes(st.session_state.current_user)

        if rows:
            latest = rows[-1]

            st.markdown(f"""
            <div class="recipe-card">
                <h3>🍽 {latest[0]}</h3>
                <p><b>🥕 Ingredients:</b> {latest[1]}</p>
                <p><b>🎯 Goal:</b> {goal}</p>
            </div>
            """, unsafe_allow_html=True)

    # ================= HISTORY =================
    for r in reversed(rows):
        st.markdown("### 📜 Recipe History")

        for r in reversed(rows):
            st.markdown(f"""
            <div class="recipe-card">
                <h4>🍳 {r[0]}</h4>
                <p>{r[1]}</p>
            </div>
            """, unsafe_allow_html=True)
# =========================
# ROUTER
# =========================
if not st.session_state.logged_in:
    login_page()
else:
    app_page()



