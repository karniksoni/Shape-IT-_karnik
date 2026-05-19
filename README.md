# AI Fitness & Diet Planner

A full-stack AI-powered fitness and diet plan generator using:
- **Frontend**: Streamlit
- **Backend**: FastAPI
- **Database**: MongoDB
- **AI**: Gemini API

---

## Project Structure

```
fitness-planner/
├── backend/
│   ├── main.py          # FastAPI app
│   ├── models.py        # Pydantic models
│   ├── database.py      # MongoDB connection
│   └── requirements.txt
├── frontend/
│   ├── app.py           # Streamlit app
│   └── requirements.txt
├── .env.example         # Environment variables template
└── README.md
```

---

## Setup Instructions

### 1. Clone / copy the project

### 2. Set up environment variables

Copy `.env.example` to `.env` and fill in your keys:

```bash
cp .env.example .env
```

Edit `.env`:
```
ANTHROPIC_API_KEY=your_anthropic_api_key_here
MONGODB_URI=mongodb://localhost:27017   # or your MongoDB Atlas URI
DATABASE_NAME=fitness_planner
```

---

### 3. Backend Setup

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Backend runs at: http://localhost:8000
API docs at: http://localhost:8000/docs

---

### 4. Frontend Setup

```bash
cd frontend
pip install -r requirements.txt
streamlit run app.py
```

Frontend runs at: http://localhost:8501

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/generate-plan` | Generate a new fitness plan |
| GET | `/plans` | Get all saved plans |
| GET | `/plans/{plan_id}` | Get a specific plan |
| DELETE | `/plans/{plan_id}` | Delete a plan |

---

## Features

- Personalized AI-generated fitness + diet plans
- MongoDB persistence — all plans saved automatically
- Plan history viewer in the sidebar
- Copy-to-clipboard support
- Responsive Streamlit UI
