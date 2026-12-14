import streamlit as st
import sqlite3
import pandas as pd
from google import genai

# --- PAGE SETUP ---
st.set_page_config(page_title="Intelligent Meal & Grocery Assistant", page_icon="🥗", layout="wide")

# --- DATABASE SETUP (SQLite) ---
def init_db():
    conn = sqlite3.connect("meal_assistant.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS meal_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            goal TEXT,
            diet TEXT,
            plan TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def save_plan(goal, diet, plan):
    conn = sqlite3.connect("meal_assistant.db")
    c = conn.cursor()
    c.execute("INSERT INTO meal_history (goal, diet, plan) VALUES (?, ?, ?)", (goal, diet, plan))
    conn.commit()
    conn.close()

def get_history():
    conn = sqlite3.connect("meal_assistant.db")
    df = pd.read_sql_query("SELECT * FROM meal_history ORDER BY created_at DESC", conn)
    conn.close()
    return df

init_db()

# --- SIDEBAR ---
st.sidebar.title("⚙️ Settings & API Key")
api_key = st.sidebar.text_input("Enter Google Gemini API Key:", type="password")
st.sidebar.markdown("---")
st.sidebar.info("💡 **Project:** Intelligent Meal Planning & Grocery Assistant\n\n**Tech Stack:** Python, Streamlit, SQLite, Gemini AI")

# --- MAIN UI ---
st.title("🥗 Intelligent Meal Planning & Grocery Assistant")
st.write("Enter your dietary preferences, budget, and available pantry items — AI will generate a personalized meal plan and categorized grocery list for you.")

tab1, tab2 = st.tabs(["✨ Generate Meal & Grocery Plan", "📜 Saved Plans (Database)"])

with tab1:
    col1, col2 = st.columns(2)
    with col1:
        goal = st.selectbox("🎯 Health Goal:", ["Weight Loss", "Muscle Gain", "Balanced Healthy Diet", "Budget-Friendly Student Diet"])
        diet = st.selectbox("🍽️ Dietary Preference:", ["Halal / South Asian", "High Protein", "Vegetarian", "Keto / Low Carb", "No Restrictions"])
        days = st.slider("📅 Plan Duration (Days):", 1, 7, 3)
    with col2:
        budget = st.text_input("💰 Approximate Budget:", placeholder="e.g., $50 or 3000 PKR")
        pantry = st.text_area("🧊 Available Kitchen / Fridge Items (Optional):", placeholder="e.g., Chicken, eggs, tomatoes, rice, lentils...")
        allergies = st.text_input("🚫 Allergies or Disliked Foods:", placeholder="e.g., Peanuts, mushrooms, seafood...")

    if st.button("🚀 Generate Meal Plan & Grocery List", type="primary"):
        if not api_key:
            st.error("⚠️ Please paste your Google Gemini API Key in the left sidebar first!")
        else:
            with st.spinner("AI is generating your personalized meal plan and grocery list..."):
                try:
                    client = genai.Client(api_key=api_key)
                    prompt = f"""
                    Act as an expert nutritionist and smart grocery planner. Create a detailed {days}-day meal plan and a smart grocery shopping list in clean English.
                    
                    User Details:
                    - Health Goal: {goal}
                    - Dietary Preference: {diet}
                    - Budget: {budget if budget else 'Flexible'}
                    - Already Available in Kitchen/Fridge: {pantry if pantry else 'None specified'}
                    - Allergies / Avoid: {allergies if allergies else 'None'}
                    
                    Format the response clearly into two sections:
                    1. **Day-by-Day Meal Plan** (Breakfast, Lunch, Dinner, and a healthy Snack with approximate calories).
                    2. **Smart Categorized Grocery List** (Group items by Produce, Protein, Dairy, Pantry Staples, etc. Exclude items already available in the kitchen).
                    """
                    response = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=prompt
                    )
                    result_text = response.text
                    save_plan(goal, diet, result_text)
                    st.success("✅ Your meal plan and grocery list are ready and saved to the database!")
                    st.markdown(result_text)
                except Exception as e:
                    st.error(f"❌ An error occurred: {e}")

with tab2:
    st.subheader("Saved Meal Plans (SQLite Database)")
    history_df = get_history()
    if history_df.empty:
        st.info("No meal plans saved yet. Generate your first plan from the first tab!")
    else:
        for index, row in history_df.iterrows():
            with st.expander(f"📌 {row['goal']} | {row['diet']} ({row['created_at']})"):
                st.markdown(row['plan'])