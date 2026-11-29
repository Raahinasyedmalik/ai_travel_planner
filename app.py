import os
import json
import time
import streamlit as st
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

st.set_page_config(page_title="VoyageAI • Smart Travel Planner", page_icon="✈️", layout="wide")

SAVED_FILE = "saved_trips.json"

# --- Emerald Teal & Tropical Gold Theme ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
        color: #f0fdfa !important;
    }

    /* Deep Oceanic Emerald Background */
    .stApp {
        background: radial-gradient(circle at 15% 20%, rgba(16, 185, 129, 0.24) 0%, transparent 42%),
                    radial-gradient(circle at 85% 18%, rgba(6, 182, 212, 0.22) 0%, transparent 42%),
                    radial-gradient(circle at 50% 90%, rgba(245, 158, 11, 0.16) 0%, transparent 45%),
                    linear-gradient(160deg, #041311 0%, #071e1b 50%, #05161a 100%) !important;
        color: #f0fdfa !important;
    }

    /* Transparent Top Header */
    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    /* Emerald Glass Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(6, 30, 26, 0.94), rgba(8, 47, 45, 0.92)) !important;
        border-right: 1px solid rgba(45, 212, 191, 0.25);
    }
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] p {
        color: #ccfbf1 !important;
    }

    /* Tabs Styling */
    button[data-baseweb="tab"] {
        color: #99f6e4 !important;
        font-weight: 700 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #fbbf24 !important;
    }

    /* Tropical Emerald-Teal-Gold Hero Banner */
    .hero-box {
        background: linear-gradient(125deg, #065f46 0%, #0d9488 45%, #0284c7 80%, #d97706 100%);
        padding: 2.3rem 2.5rem;
        border-radius: 22px;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 14px 40px rgba(13, 148, 136, 0.35);
        border: 1px solid rgba(255, 255, 255, 0.25);
    }
    .hero-badge {
        display: inline-block;
        background: rgba(255, 255, 255, 0.22);
        backdrop-filter: blur(8px);
        padding: 5px 15px;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 700;
        letter-spacing: 0.6px;
        margin-bottom: 0.7rem;
    }
    .hero-title {
        font-size: 2.4rem;
        font-weight: 800;
        margin: 0;
        line-height: 1.2;
        text-shadow: 0 2px 10px rgba(0,0,0,0.22);
    }
    .hero-sub {
        font-size: 1.02rem;
        opacity: 0.95;
        margin-top: 0.55rem;
    }

    /* Multi-Color Tropical Budget Cards */
    .budget-card-0 { background: linear-gradient(135deg, #059669, #10b981); }
    .budget-card-1 { background: linear-gradient(135deg, #0284c7, #06b6d4); }
    .budget-card-2 { background: linear-gradient(135deg, #d97706, #f59e0b); }
    .budget-card-3 { background: linear-gradient(135deg, #0f766e, #14b8a6); }
    .budget-card-4 { background: linear-gradient(135deg, #ea580c, #fb923c); }

    .budget-card {
        border-radius: 18px;
        padding: 1.2rem 1.3rem;
        text-align: center;
        color: #ffffff;
        box-shadow: 0 10px 25px rgba(0,0,0,0.35);
        border: 1px solid rgba(255,255,255,0.22);
    }
    .budget-label {
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        opacity: 0.92;
        font-weight: 700;
    }
    .budget-val {
        font-size: 1.5rem;
        font-weight: 800;
        margin-top: 5px;
    }

    /* Teal-Gold Map Pill Links */
    .map-pill {
        display: inline-block;
        background: linear-gradient(135deg, #0d9488, #0284c7);
        color: #ffffff !important;
        text-decoration: none !important;
        padding: 8px 15px;
        border-radius: 999px;
        margin: 5px 6px 5px 0;
        font-size: 0.88rem;
        font-weight: 700;
        box-shadow: 0 4px 14px rgba(13, 148, 136, 0.3);
    }
    .map-pill:hover {
        background: linear-gradient(135deg, #d97706, #f59e0b);
        color: #ffffff !important;
    }

    /* Glassmorphism Activity Card */
    .act-card {
        background: rgba(10, 42, 38, 0.72);
        backdrop-filter: blur(10px);
        border-left: 5px solid #2dd4bf;
        border-top: 1px solid rgba(255,255,255,0.08);
        border-radius: 14px;
        padding: 1rem 1.25rem;
        margin-bottom: 0.9rem;
    }
    .act-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 6px;
    }
    .time-badge {
        background: linear-gradient(135deg, #0d9488, #06b6d4);
        color: #ffffff;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 700;
    }
    .cost-badge {
        background: linear-gradient(135deg, #d97706, #f59e0b);
        color: #ffffff;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 700;
    }
    .place-title {
        font-size: 1.1rem;
        font-weight: 800;
        color: #5eead4;
        margin: 5px 0;
    }
    .place-desc {
        font-size: 0.93rem;
        color: #e2e8f0;
        line-height: 1.55;
    }

    /* Warm Golden Restaurant Bar */
    .food-bar {
        background: linear-gradient(90deg, #b45309, #d97706);
        color: #ffffff;
        border-radius: 12px;
        padding: 0.8rem 1.1rem;
        margin-top: 0.6rem;
        font-size: 0.92rem;
        font-weight: 600;
        box-shadow: 0 4px 14px rgba(217, 119, 6, 0.3);
    }

    /* Tip Box */
    .tip-box {
        background: rgba(20, 184, 166, 0.16);
        border-left: 4px solid #fbbf24;
        color: #f0fdfa;
        padding: 0.65rem 0.95rem;
        border-radius: 10px;
        margin-bottom: 0.55rem;
        font-size: 0.92rem;
    }
</style>
""", unsafe_allow_html=True)


# --- Structured Output Schema ---
class BudgetItem(BaseModel):
    category: str = Field(description="Stay, Food, Transport, or Activities")
    amount: str


class Activity(BaseModel):
    time_of_day: str = Field(description="Morning, Afternoon, or Evening")
    place_name: str
    description: str
    estimated_cost: str


class DayPlan(BaseModel):
    day: int
    theme: str
    activities: list[Activity]
    recommended_restaurants: list[str]


class TravelItinerary(BaseModel):
    destination: str
    duration_days: int
    total_budget: str
    budget_breakdown: list[BudgetItem]
    must_visit_places: list[str]
    day_by_day: list[DayPlan]
    travel_tips: list[str]


# --- Persistence Helpers ---
def load_saved_trips():
    if os.path.exists(SAVED_FILE):
        with open(SAVED_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def save_trip(trip_data):
    trips = load_saved_trips()
    trips.insert(0, trip_data)
    with open(SAVED_FILE, "w", encoding="utf-8") as f:
        json.dump(trips, f, indent=2, ensure_ascii=False)


def render_itinerary(data: dict):
    st.markdown(
        f"## 🌍 {data['destination']} • {data['duration_days']}-Day Escape "
        f"<span style='font-size:1rem; background:linear-gradient(135deg,#0d9488,#f59e0b); color:white; padding:5px 14px; border-radius:999px; vertical-align:middle;'>{data['total_budget']}</span>",
        unsafe_allow_html=True
    )

    cols = st.columns(len(data["budget_breakdown"]))
    for idx, (col, item) in enumerate(zip(cols, data["budget_breakdown"])):
        color_cls = f"budget-card-{idx % 5}"
        col.markdown(
            f"""
            <div class="budget-card {color_cls}">
                <div class="budget-label">{item['category']}</div>
                <div class="budget-val">{item['amount']}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.write("")
    col1, col2 = st.columns([1.2, 1])

    with col1:
        st.markdown("### 📍 Must-Visit Spots (Click for Maps)")
        pills_html = ""
        for place in data["must_visit_places"]:
            maps_url = f"https://www.google.com/maps/search/?api=1&query={place.replace(' ', '+')}+{data['destination'].replace(' ', '+')}"
            pills_html += f'<a class="map-pill" href="{maps_url}" target="_blank">🗺️ {place} ↗</a>'
        st.markdown(pills_html, unsafe_allow_html=True)

    with col2:
        st.markdown("### 💡 Smart Travel Tips")
        for tip in data["travel_tips"]:
            st.markdown(f'<div class="tip-box">✨ {tip}</div>', unsafe_allow_html=True)

    st.divider()
    st.markdown("### 🗓️ Day-by-Day Journey")

    for day in data["day_by_day"]:
        with st.expander(f"🌴 Day {day['day']} — {day['theme']}", expanded=True):
            for act in day["activities"]:
                st.markdown(
                    f"""
                    <div class="act-card">
                        <div class="act-header">
                            <span class="time-badge">🕒 {act['time_of_day']}</span>
                            <span class="cost-badge">💰 {act['estimated_cost']}</span>
                        </div>
                        <div class="place-title">{act['place_name']}</div>
                        <div class="place-desc">{act['description']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            st.markdown(
                f"""
                <div class="food-bar">
                    🍽️ <b>Must-Try Restaurants:</b> {' &nbsp;•&nbsp; '.join(day['recommended_restaurants'])}
                </div>
                """,
                unsafe_allow_html=True
            )


# --- Sidebar Controls ---
with st.sidebar:
    st.markdown("## 🧭 Plan Your Trip")
    api_key = st.text_input("🔑 Gemini API Key", type="password", placeholder="Paste your API key...")
    destination = st.text_input("📍 Where to?", placeholder="e.g., Munnar, Bali, Tokyo")
    days = st.slider("📅 Trip Duration (Days)", min_value=1, max_value=10, value=3)
    budget = st.text_input("💵 Total Budget", placeholder="e.g., ₹15,000 or $1,000")
    travel_style = st.selectbox(
        "🎒 Travel Vibe",
        ["Balanced & Sightseeing", "Budget Backpacking", "Food & Culture", "Luxury & Relaxation", "Adventure & Nature"]
    )
    st.write("")
    generate_btn = st.button("🚀 Generate Dream Itinerary", type="primary", use_container_width=True)

# --- Hero Header ---
st.markdown("""
<div class="hero-box">
    <div class="hero-badge">✨ POWERED BY GEMINI AI</div>
    <div class="hero-title">VoyageAI — Smart Travel Planner</div>
    <div class="hero-sub">Enter your destination and budget to craft a personalized day-by-day itinerary with local food gems, cost estimates, and instant Google Maps navigation.</div>
</div>
""", unsafe_allow_html=True)

tab_plan, tab_saved = st.tabs(["🗺️ Explore & Plan", "🔖 Saved Trips"])

with tab_plan:
    if generate_btn:
        if not api_key:
            st.error("Please enter your Gemini API Key in the sidebar.")
        elif not destination or not budget:
            st.error("Please enter both a destination and a budget.")
        else:
            with st.spinner(f"✨ Crafting your {days}-day {destination} adventure..."):
                client = genai.Client(api_key=api_key)
                prompt = (
                    f"Create a detailed {days}-day travel itinerary for {destination} "
                    f"with a total budget of {budget}. Travel style: {travel_style}. "
                    f"Include realistic local restaurants, must-visit attractions, cost estimates, and practical tips."
                )
                models_to_try = ["gemini-3.8-flash", "gemini-3.5-flash-lite", "gemini-2.5-flash-lite"]
                last_error = ""
                for model_name in models_to_try:
                    try:
                        response = client.models.generate_content(
                            model=model_name,
                            contents=prompt,
                            config=types.GenerateContentConfig(
                                response_mime_type="application/json",
                                response_schema=TravelItinerary,
                                temperature=0.4,
                            ),
                        )
                        st.session_state["current_trip"] = json.loads(response.text)
                        last_error = ""
                        break
                    except Exception as e:
                        last_error = str(e)
                        time.sleep(1)
                if last_error:
                    st.error(f"API Error: {last_error}")

    if "current_trip" in st.session_state:
        trip = st.session_state["current_trip"]
        col_save, _ = st.columns([1, 4])
        with col_save:
            if st.button("💾 Save This Trip", use_container_width=True):
                save_trip(trip)
                st.toast("Trip saved to your collection!", icon="🔖")
        render_itinerary(trip)
    else:
        st.info("👈 Fill in your destination, budget, and API key on the left sidebar and click **Generate Dream Itinerary**!")

with tab_saved:
    saved_trips = load_saved_trips()
    if not saved_trips:
        st.write("No trips saved yet. Generate an itinerary and click **Save This Trip**!")
    else:
        for saved in saved_trips:
            with st.expander(f"✈️ {saved['destination']} • {saved['duration_days']} Days ({saved['total_budget']})"):
                render_itinerary(saved)