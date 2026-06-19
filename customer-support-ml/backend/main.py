from datetime import datetime
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from database import create_ticket, get_all_tickets, init_db
from text_utils import normalize_text, override_ticket_type


BASE_DIR = Path(__file__).resolve().parents[1]
MODEL_PATH = BASE_DIR / "model" / "model.pkl"
VECTORIZER_PATH = BASE_DIR / "model" / "vectorizer.pkl"
DATASET_PATH = BASE_DIR / "dataset" / "customer_support_tickets.csv"
FRONTEND_DIR = BASE_DIR / "frontend"


app = FastAPI(title="AI-Powered Customer Support Ticket Classification System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


class PredictRequest(BaseModel):
    subject: str = Field(..., min_length=1)
    description: str = Field(..., min_length=1)


class PredictResponse(BaseModel):
    predicted_ticket_type: str


class TicketCreateRequest(BaseModel):
    subject: str = Field(..., min_length=1)
    description: str = Field(..., min_length=1)
    predicted_type: str = Field(..., min_length=1)


model = None
vectorizer = None


@app.on_event("startup")
def startup_event() -> None:
    global model, vectorizer

    init_db()

    if MODEL_PATH.exists() and VECTORIZER_PATH.exists():
        model = joblib.load(MODEL_PATH)
        vectorizer = joblib.load(VECTORIZER_PATH)


@app.get("/")
def serve_index() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/analytics-page")
def serve_analytics_page() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "analytics.html")


@app.post("/predict", response_model=PredictResponse)
def predict_ticket_type(payload: PredictRequest) -> PredictResponse:
    if model is None or vectorizer is None:
        raise HTTPException(
            status_code=500,
            detail="Model files are missing. Run backend/train_model.py first.",
        )

    combined_text = normalize_text(f"{payload.subject} {payload.description}")
    text_features = vectorizer.transform([combined_text])
    prediction = model.predict(text_features)[0]

    final_label = override_ticket_type(payload.subject, payload.description, str(prediction))
    return PredictResponse(predicted_ticket_type=final_label)


@app.post("/tickets")
def save_ticket(payload: TicketCreateRequest) -> dict:
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    predicted_type = override_ticket_type(payload.subject, payload.description, payload.predicted_type)
    ticket_id = create_ticket(
        subject=payload.subject,
        description=payload.description,
        predicted_type=predicted_type,
        created_at=created_at,
    )

    return {
        "id": ticket_id,
        "subject": payload.subject,
        "description": payload.description,
        "predicted_type": predicted_type,
        "created_at": created_at,
    }


@app.get("/tickets")
def list_tickets() -> list[dict]:
    return get_all_tickets()


@app.get("/analytics")
def analytics() -> dict:
    if not DATASET_PATH.exists():
        raise HTTPException(status_code=404, detail="Dataset not found.")

    df = pd.read_csv(DATASET_PATH)

    ticket_type_counts = (
        df["Ticket Type"].fillna("Unknown").astype(str).value_counts().to_dict()
    )
    priority_counts = (
        df["Ticket Priority"].fillna("Unknown").astype(str).value_counts().to_dict()
    )
    status_counts = (
        df["Ticket Status"].fillna("Unknown").astype(str).value_counts().to_dict()
    )

    return {
        "ticket_type": ticket_type_counts,
        "priority": priority_counts,
        "status": status_counts,
    }
