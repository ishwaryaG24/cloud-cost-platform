"""
Populate the database with sample data so the API and dashboard
have something to show immediately — no real cloud credentials needed yet.

Run:
    python seed_data.py
"""
import random
from datetime import date, timedelta

from database import Base, engine, SessionLocal
from models import (
    Organization,
    CloudAccount,
    CostRecord,
    Budget,
    IdleResource,
    Recommendation,
)

Base.metadata.create_all(bind=engine)
db = SessionLocal()

# ---- Organization ----
org = db.query(Organization).filter(Organization.name == "Demo Org").first()
if not org:
    org = Organization(name="Demo Org")
    db.add(org)
    db.commit()
    db.refresh(org)

ORG_ID = org.id

# ---- Cloud Accounts ----
if not db.query(CloudAccount).filter(CloudAccount.org_id == ORG_ID).first():
    db.add_all([
        CloudAccount(org_id=ORG_ID, provider="AWS", account_label="Production AWS", external_account_id="123456789012"),
        CloudAccount(org_id=ORG_ID, provider="Azure", account_label="Main Azure Sub", external_account_id="az-sub-001"),
        CloudAccount(org_id=ORG_ID, provider="GCP", account_label="Primary GCP Project", external_account_id="gcp-proj-001"),
    ])
    db.commit()

# ---- Cost Records (last 90 days, 3 providers x several services) ----
if not db.query(CostRecord).filter(CostRecord.org_id == ORG_ID).first():
    services = {
        "AWS": [("EC2", 270), ("S3", 95), ("RDS", 140)],
        "Azure": [("Azure VMs", 115), ("Blob Storage", 60), ("Azure SQL", 80)],
        "GCP": [("Compute Engine", 35), ("BigQuery", 70), ("Cloud Storage", 20), ("Dialogflow CX", 12)],
    }

    today = date.today()
    records = []
    for days_ago in range(90, 0, -1):
        d = today - timedelta(days=days_ago)
        # gentle upward trend + randomness so charts/forecast look realistic
        trend_factor = 1 + (90 - days_ago) * 0.004
        for provider, service_list in services.items():
            for service, base_cost in service_list:
                cost = round(base_cost * trend_factor * random.uniform(0.85, 1.15), 2)
                records.append(CostRecord(
                    org_id=ORG_ID, provider=provider, service=service,
                    region="us-east-1" if provider == "AWS" else "default",
                    cost=cost, date=d,
                ))
    db.add_all(records)
    db.commit()

# ---- Budgets ----
if not db.query(Budget).filter(Budget.org_id == ORG_ID).first():
    db.add_all([
        Budget(org_id=ORG_ID, name="Production Budget", amount=20000, threshold_1=80, threshold_2=90, threshold_3=100),
        Budget(org_id=ORG_ID, name="Staging Budget", amount=8000, threshold_1=80, threshold_2=90, threshold_3=100),
    ])
    db.commit()

# ---- Idle Resources ----
if not db.query(IdleResource).filter(IdleResource.org_id == ORG_ID).first():
    db.add_all([
        IdleResource(org_id=ORG_ID, provider="AWS", resource_id="i-123456", resource_type="EC2 (m5.4xlarge)",
                     usage_metric="1% CPU", days_running=40, suggested_action="Stop Instance", estimated_savings=120),
        IdleResource(org_id=ORG_ID, provider="AWS", resource_id="vol-889210", resource_type="Unattached EBS",
                     usage_metric="0%", days_running=62, suggested_action="Delete", estimated_savings=40),
        IdleResource(org_id=ORG_ID, provider="Azure", resource_id="vm-prod-07", resource_type="Azure VM",
                     usage_metric="3% CPU", days_running=21, suggested_action="Resize", estimated_savings=210),
        IdleResource(org_id=ORG_ID, provider="GCP", resource_id="disk-gcp-19", resource_type="Persistent Disk",
                     usage_metric="0%", days_running=90, suggested_action="Delete", estimated_savings=65),
    ])
    db.commit()

# ---- Recommendations ----
if not db.query(Recommendation).filter(Recommendation.org_id == ORG_ID).first():
    db.add_all([
        Recommendation(org_id=ORG_ID, title="Resize oversized EC2 instance",
                        detail="m5.4xlarge -> m5.large, avg CPU 8%", monthly_savings=430),
        Recommendation(org_id=ORG_ID, title="Purchase Reserved Instances",
                        detail="12 EC2 instances running steady 24/7 for 90+ days", monthly_savings=310),
        Recommendation(org_id=ORG_ID, title="Schedule dev servers to shut down nightly",
                        detail="8 non-prod instances idle 10pm-7am", monthly_savings=180),
        Recommendation(org_id=ORG_ID, title="Switch batch workloads to Spot Instances",
                        detail="Nightly ETL jobs, fault-tolerant", monthly_savings=260),
    ])
    db.commit()

print(f"Seed complete. org_id = {ORG_ID}")
print("Try: http://127.0.0.1:8000/api/costs/summary?org_id=" + str(ORG_ID))
db.close()