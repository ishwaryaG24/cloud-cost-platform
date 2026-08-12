"""
Cloud Cost Optimization Platform — Backend Entry Point

Run locally:
    pip install -r requirements.txt
    uvicorn main:app --reload

Then open:
    http://127.0.0.1:8000/docs   (interactive API docs)
"""
import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.background import BackgroundScheduler

from database import Base, engine
from routers import costs, budgets, idle_resources, recommendations, forecast, dialogflow_webhook
from routers.cloud_sync import sync_real_costs

load_dotenv()  # reads backend/.env if present

# Creates all tables defined in models/tables.py if they don't exist yet
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Cloud Cost Optimization Platform API",
    description="Backend for multi-cloud cost analysis, budgets, idle detection, and forecasting.",
    version="0.1.0",
)

# Allow the React frontend to call this API.
# Local dev default is Vite's port; override with FRONTEND_URL in .env for deployment.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Background scheduler: pulls real AWS/Azure/GCP cost data into the `costs`
# table every SYNC_INTERVAL_MINUTES (default 30). Providers without
# credentials in .env are skipped automatically (see routers/cloud_sync.py).
scheduler = BackgroundScheduler()
sync_interval = int(os.getenv("SYNC_INTERVAL_MINUTES", "30"))
scheduler.add_job(sync_real_costs, "interval", minutes=sync_interval)
scheduler.start()

app.include_router(costs.router)
app.include_router(budgets.router)
app.include_router(idle_resources.router)
app.include_router(recommendations.router)
app.include_router(forecast.router)
app.include_router(dialogflow_webhook.router)


@app.get("/")
def root():
    return {"status": "ok", "message": "Cloud Cost Optimization Platform API is running"}
