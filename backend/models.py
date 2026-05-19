from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class PlanRequest(BaseModel):
    age: int = Field(
        ...,
        ge=10,
        le=90,
        description="User age in years"
    )

    weight: float = Field(
        ...,
        ge=20,
        le=300,
        description="User weight in kg"
    )

    height: float = Field(
        ...,
        ge=100,
        le=250,
        description="User height in cm"
    )

    gender: str = Field(
        ...,
        description="Male / Female / Other"
    )

    goal: str = Field(
        ...,
        description="Muscle Gain / Fat Loss"
    )

    activity_level: str = Field(
        ...,
        description="Sedentary / Lightly active / Moderately active / Very active"
    )

    dietary_preference: Optional[str] = Field(
        default="Indian lifestyle, affordable meals",
        description="Any dietary restrictions or preferences"
    )

    # NEW ADVANCED FIELDS

    food_consumption: str = Field(
        ...,
        description="Type of food lifestyle such as Vegetarian, Vegan, Eggetarian, or Non-Vegetarian"
    )

    fitness_ability_level: str = Field(
        ...,
        description="Fitness experience level such as Beginner, Intermediate, or Advanced"
    )

    injury_blockers: Optional[str] = Field(
        default="None",
        description="Any injury, pain, posture issue, or physical limitation affecting workouts"
    )

    daily_time_commitment: str = Field(
        ...,
        description="Time user can dedicate daily or weekly for workouts"
    )

    primary_goal: str = Field(
        ...,
        description="Detailed body transformation or health objective"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "age": 22,
                "weight": 68,
                "height": 172,
                "gender": "Male",
                "goal": "Muscle Gain",
                "activity_level": "Lightly active (light exercise 1–3 days/week)",
                "dietary_preference": "Indian vegetarian, affordable meals",
                "food_consumption": "Vegetarian",
                "fitness_ability_level": "Beginner",
                "injury_blockers": "Lower Back Pain",
                "daily_time_commitment": "45 minutes per day, 4 days a week",
                "primary_goal": "Build muscle definition and improve posture"
            }
        }   


class PlanResponse(BaseModel):
    plan_id: str
    plan_text: str
    user_details: PlanRequest
    created_at: datetime


class PlanSummary(BaseModel):
    plan_id: str
    goal: str
    age: int
    weight: float
    gender: str
    created_at: datetime