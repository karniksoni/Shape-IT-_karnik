import os
from datetime import datetime
from typing import List
from contextlib import asynccontextmanager

from google import genai
from bson import ObjectId
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from database import connect_db, close_db, get_plans_collection
from models import PlanRequest, PlanResponse, PlanSummary


# ─────────────────────────────────────────────────────────────
# Load Environment Variables
# ─────────────────────────────────────────────────────────────

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file")


# ─────────────────────────────────────────────────────────────
# Configure Gemini
# ─────────────────────────────────────────────────────────────

client = genai.Client(api_key=GEMINI_API_KEY)


# ─────────────────────────────────────────────────────────────
# Database Lifespan
# ─────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    yield
    await close_db()


# ─────────────────────────────────────────────────────────────
# FastAPI App
# ─────────────────────────────────────────────────────────────

app = FastAPI(
    title="Fitness & Diet Planner",
    description="Generate personalized AI fitness and diet plans",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─────────────────────────────────────────────────────────────
# Prompt Builder
# ─────────────────────────────────────────────────────────────

def build_prompt(req: PlanRequest) -> str:
    return f"""
You are a certified fitness trainer and nutritionist with 10+ years of experience.

Create a personalized fitness and diet plan for a beginner with the following details:

Age: {req.age}
Weight: {req.weight} kg
Height: {req.height} cm
Gender: {req.gender}
Goal: {req.goal}
Activity Level: {req.activity_level}
Dietary Preference: {req.dietary_preference or "Indian lifestyle, affordable meals"}
Food Consumption: {req.food_consumption}
Fitness Ability Level: {req.fitness_ability_level}
Injury / Physical Limitations: {req.injury_blockers}
Daily Time Commitment: {req.daily_time_commitment}
Primary Goal: {req.primary_goal}

INSTRUCTIONS:
- Keep everything SIMPLE and beginner-friendly
- Avoid extreme diets or risky exercises
- Focus on sustainable results
- Include home workout options
- Keep meals affordable
- Customize exercises according to injury limitations
- Match workouts according to user's available time
- Respect food preferences strictly
- Design realistic Indian meal plans

OUTPUT FORMAT:

🔥 GOAL SUMMARY:
(2–3 lines)

🔥 DAILY CALORIE INTAKE:
(calories + protein/carbs/fats)

🔥 5-DAY WORKOUT PLAN:
Day 1:
- Focus:
- Exercises:

Day 2:
- Focus:
- Exercises:

Day 3:
- Focus:
- Exercises:

Day 4:
- Focus:
- Exercises:

Day 5:
- Focus:
- Exercises:

🔥 MEAL PLAN:
Breakfast:
Mid-morning snack:
Lunch:
Pre-workout:
Post-workout:
Dinner:

🔥 TIPS:
- Tip 1
- Tip 2
- Tip 3
- Tip 4
- Tip 5

Do NOT return JSON.
"""


# ─────────────────────────────────────────────────────────────
# Routes
# ─────────────────────────────────────────────────────────────

@app.post("/generate-plan", response_model=PlanResponse)
async def generate_plan(req: PlanRequest):

    try:
        print("Request Received:", req)

        # Build Prompt
        prompt = build_prompt(req)

        print("Sending request to Gemini...")

        # Generate AI Response
        response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
)

        # Extract text
        plan_text = response.text

        print("Plan Generated Successfully")

        # MongoDB Collection
        collection = get_plans_collection()

        # Save to DB
        doc = {
            "plan_text": plan_text,
            "user_details": req.model_dump(),
            "created_at": datetime.utcnow(),
        }

        result = await collection.insert_one(doc)

        return PlanResponse(
            plan_id=str(result.inserted_id),
            plan_text=plan_text,
            user_details=req,
            created_at=doc["created_at"],
        )

    except Exception as e:
        print("FULL ERROR:", str(e))

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ─────────────────────────────────────────────────────────────
# Get All Plans
# ─────────────────────────────────────────────────────────────

@app.get("/plans", response_model=List[PlanSummary])
async def get_all_plans():

    collection = get_plans_collection()

    cursor = collection.find(
        {},
        {"plan_text": 0}
    ).sort("created_at", -1)

    plans = []

    async for doc in cursor:
        plans.append(
            PlanSummary(
                plan_id=str(doc["_id"]),
                goal=doc["user_details"]["goal"],
                age=doc["user_details"]["age"],
                weight=doc["user_details"]["weight"],
                gender=doc["user_details"]["gender"],
                created_at=doc["created_at"],
            )
        )

    return plans


# ─────────────────────────────────────────────────────────────
# Get Single Plan
# ─────────────────────────────────────────────────────────────

@app.get("/plans/{plan_id}", response_model=PlanResponse)
async def get_plan(plan_id: str):

    try:
        oid = ObjectId(plan_id)

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid plan ID"
        )

    collection = get_plans_collection()

    doc = await collection.find_one({"_id": oid})

    if not doc:
        raise HTTPException(
            status_code=404,
            detail="Plan not found"
        )

    return PlanResponse(
        plan_id=str(doc["_id"]),
        plan_text=doc["plan_text"],
        user_details=PlanRequest(**doc["user_details"]),
        created_at=doc["created_at"],
    )


# ─────────────────────────────────────────────────────────────
# Delete Plan
# ─────────────────────────────────────────────────────────────

@app.delete("/plans/{plan_id}")
async def delete_plan(plan_id: str):

    try:
        oid = ObjectId(plan_id)

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid plan ID"
        )

    collection = get_plans_collection()

    result = await collection.delete_one({"_id": oid})

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Plan not found"
        )

    return {
        "message": "Plan deleted successfully",
        "plan_id": plan_id
    }


# ─────────────────────────────────────────────────────────────
# Health Check
# ─────────────────────────────────────────────────────────────

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "AI Fitness Planner API"
    }