import os
import requests
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")

# ─── Page config ─────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="AI Fitness Planner",
    page_icon="💪",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ──────────────────────────────────────────────────────────────

st.markdown("""
<style>
    /* Main header */
    .main-header {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        padding: 2rem 2rem 1.5rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        text-align: center;
    }
    .main-header h1 {
        color: #e94560;
        font-size: 2.2rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .main-header p {
        color: #a8b2c3;
        margin: 0.4rem 0 0;
        font-size: 1rem;
    }

    /* Plan output box */
    .plan-box {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 1.5rem 1.75rem;
        font-size: 0.95rem;
        line-height: 1.85;
        white-space: pre-wrap;
        color: #1e293b;
        font-family: 'Segoe UI', sans-serif;
    }

    /* Section emoji titles in plan */
    .plan-box strong { color: #e94560; }

    /* History card */
    .history-card {
        background: #f1f5f9;
        border-left: 3px solid #e94560;
        border-radius: 6px;
        padding: 0.6rem 0.9rem;
        margin-bottom: 0.5rem;
        cursor: pointer;
    }
    .history-card small { color: #64748b; }

    /* Metric chips */
    .chip {
        display: inline-block;
        background: #e94560;
        color: white;
        border-radius: 20px;
        padding: 2px 12px;
        font-size: 0.78rem;
        font-weight: 600;
        margin-right: 4px;
    }

    /* Streamlit overrides */
    .stButton > button {
        background: #e94560;
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.55rem 1.5rem;
        font-size: 1rem;
        width: 100%;
    }
    .stButton > button:hover {
        background: #c73652;
        color: white;
    }
    div[data-testid="stSidebarContent"] { background: #f8fafc; }
</style>
""", unsafe_allow_html=True)


# ─── Helpers ─────────────────────────────────────────────────────────────────

def api_post(endpoint: str, payload: dict) -> dict | None:
    try:
        r = requests.post(f"{API_BASE}{endpoint}", json=payload, timeout=300)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to the backend. Make sure FastAPI is running on port 8000.")
    except requests.exceptions.HTTPError as e:
        detail = e.response.json().get("detail", str(e)) if e.response else str(e)
        st.error(f"❌ API error: {detail}")
    except Exception as e:
        st.error(f"❌ Unexpected error: {e}")
    return None


def api_get(endpoint: str) -> dict | list | None:
    try:
        r = requests.get(f"{API_BASE}{endpoint}", timeout=15)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        st.sidebar.warning("⚠️ Backend offline — history unavailable.")
    except Exception:
        pass
    return None


def api_delete(endpoint: str) -> bool:
    try:
        r = requests.delete(f"{API_BASE}{endpoint}", timeout=10)
        r.raise_for_status()
        return True
    except Exception:
        return False


def fmt_date(iso: str) -> str:
    try:
        return datetime.fromisoformat(iso.replace("Z", "")).strftime("%d %b %Y, %I:%M %p")
    except Exception:
        return iso


# ─── Sidebar — Plan History ──────────────────────────────────────────────────

with st.sidebar:
    st.markdown("## 📋 Plan History")

    if st.button("🔄 Refresh history"):
        st.rerun()

    plans = api_get("/plans") or []

    if not plans:
        st.info("No saved plans yet. Generate your first plan!")
    else:
        for plan in plans:
            label = f"{'💪' if plan['goal'] == 'Muscle Gain' else '🔥'} {plan['goal']}"
            with st.expander(f"{label} — {fmt_date(plan['created_at'])}"):
                st.markdown(f"""
                **Age:** {plan['age']} &nbsp;|&nbsp; **Weight:** {plan['weight']} kg &nbsp;|&nbsp; **Gender:** {plan['gender']}
                """)
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("📄 Load", key=f"load_{plan['plan_id']}"):
                        full = api_get(f"/plans/{plan['plan_id']}")
                        if full:
                            st.session_state["loaded_plan"] = full["plan_text"]
                            st.session_state["loaded_meta"] = plan
                            st.rerun()
                with col2:
                    if st.button("🗑️ Delete", key=f"del_{plan['plan_id']}"):
                        if api_delete(f"/plans/{plan['plan_id']}"):
                            st.success("Deleted!")
                            st.rerun()

    st.markdown("---")
    st.markdown("**Backend:** `http://localhost:8000`")
    st.markdown("[📖 API Docs](http://localhost:8000/docs)", unsafe_allow_html=True)


# ─── Main ────────────────────────────────────────────────────────────────────

st.markdown("""
<div class="main-header">
  <h1>💪 Fitness & Diet Planner</h1>
  
</div>
""", unsafe_allow_html=True)

# Check if a plan was loaded from history
if "loaded_plan" in st.session_state:
    meta = st.session_state.get("loaded_meta", {})
    st.success(f"📂 Loaded plan from history — {meta.get('goal', '')} · {fmt_date(meta.get('created_at', ''))}")
    st.markdown("### Your Saved Plan")
    st.markdown(f'<div class="plan-box">{st.session_state["loaded_plan"]}</div>', unsafe_allow_html=True)
    if st.button("✏️ Generate a new plan instead"):
        del st.session_state["loaded_plan"]
        del st.session_state["loaded_meta"]
        st.rerun()
    st.stop()

# ─── Form ────────────────────────────────────────────────────────────────────

st.markdown("### Enter your details")

col1, col2, col3 = st.columns(3)

with col1:
    age = st.number_input("Age", min_value=10, max_value=90, value=22, step=1)
    gender = st.selectbox("Gender", ["Male", "Female", "Other"])

with col2:
    weight = st.number_input("Weight (kg)", min_value=20.0, max_value=300.0, value=68.0, step=0.5)
    height = st.number_input("Height (cm)", min_value=100.0, max_value=250.0, value=172.0, step=0.5)

with col3:
    goal = st.selectbox("Fitness Goal", ["Muscle Gain", "Fat Loss"])
    activity_level = st.selectbox(
        "Activity Level",
        [
            "Sedentary (desk job, little movement)",
            "Lightly active (light exercise 1–3 days/week)",
            "Moderately active (exercise 3–5 days/week)",
            "Very active (intense exercise daily)",
        ],
        index=1,
    )

dietary_preference = st.text_input(
    "Dietary preference / restrictions (optional)",
    placeholder="e.g. vegetarian, no dairy, Indian meals, South Indian preferred",
    value="Indian lifestyle, affordable meals",
)




food_consumption = st.selectbox(
    "Food Consumption",
    [
        "Vegetarian (Includes dairy, no eggs, no meat)",
        "Eggetarian (Eggs allowed, no meat)",
        "Non-Vegetarian (Chicken/Fish allowed)",
        "Vegan (No dairy or animal products)",
        "Keto Diet",
        "High Protein Indian Diet",
        "Jain Diet",
        "Gluten-Free Diet",
        "Low Carb Diet",
        "South Indian Food Preference",
        "North Indian Food Preference",
    ]
)

fitness_ability_level = st.selectbox(
    "Fitness Ability Level",
    [
        "Beginner (Has never lifted weights or trained consistently)",
        "Intermediate (Can perform basic exercises comfortably)",
        "Advanced (Regular gym training experience)",
        "Athletic (High stamina and strength training background)",
    ]
)

injury_blockers = st.multiselect(
    "Injury / Physical Limitations",
    [
        "None",
        "Lower Back Pain",
        "Knee Pain",
        "Shoulder Pain",
        "Neck Stiffness",
        "Ankle Weakness",
        "Wrist Pain",
        "Sciatica",
        "Posture Issues",
        "Obesity-related joint stress",
        "Flat Feet",
        "Asthma",
        "Breathing Issues",
        "Recent Surgery Recovery",
        "Hip Mobility Issues",
        "Tight Hamstrings",
        "Sedentary Lifestyle Stiffness",
    ],
    default=["None"]
)

daily_time_commitment = st.selectbox(
    "Daily Workout Commitment",
    [
        "20 minutes per day, 3 days a week",
        "30 minutes per day, 4 days a week",
        "45 minutes per day, 4 days a week",
        "1 hour per day, 5 days a week",
        "1.5 hours per day, 5 days a week",
        "2 hours per day, 6 days a week",
    ]
)

primary_goal = st.selectbox(
    "Primary Transformation Goal",
    [
        "Build muscle definition and improve posture",
        "Fat loss and lean body transformation",
        "Gain healthy body weight",
        "Improve stamina and endurance",
        "Athletic body recomposition",
        "Reduce belly fat and chest fat",
        "Increase strength naturally",
        "Improve flexibility and mobility",
        "Bodybuilding aesthetics",
        "Home workout transformation",
    ]
)

injury_blockers_text = ", ".join(injury_blockers)

st.markdown("")
generate = st.button("🚀 Generate My Personalized Plan")

# ─── Generate ────────────────────────────────────────────────────────────────

if generate:
    payload = {
        "age": int(age),
        "weight": float(weight),
        "height": float(height),
        "gender": gender,
        "goal": goal,
        "activity_level": activity_level,
        "dietary_preference": dietary_preference or "Indian lifestyle, affordable meals",
        
        "food_consumption": food_consumption,
        "fitness_ability_level": fitness_ability_level,
        "injury_blockers": injury_blockers_text,
        "daily_time_commitment": daily_time_commitment,
        "primary_goal": primary_goal,
    }

    with st.spinner("Loading..."):
        result = api_post("/generate-plan", payload)

    if result:
        st.success(f"✅ Plan generated and saved! (ID: `{result['plan_id']}`)")

        # Summary chips
        st.markdown(f"""
        <div style="margin: 0.75rem 0;">
            <span class="chip">{'💪 ' + goal}</span>
            <span class="chip">Age {age}</span>
            <span class="chip">{weight} kg</span>
            <span class="chip">{height} cm</span>
            <span class="chip">{gender}</span>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("### 📋 Your Plan")
        st.markdown(f'<div class="plan-box">{result["plan_text"]}</div>', unsafe_allow_html=True)

        # Download button
        st.download_button(
            label="⬇️ Download Plan as .txt",
            data=result["plan_text"],
            file_name=f"fitness_plan_{result['plan_id'][:8]}.txt",
            mime="text/plain",
        )
