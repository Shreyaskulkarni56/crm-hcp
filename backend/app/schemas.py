from pydantic import BaseModel
from datetime import date

class HCPCreate(BaseModel):
    name: str
    specialization: str
    hospital: str
    city: str
    contact: str

class InteractionCreate(BaseModel):
    hcp_id: int
    rep_id: int
    interaction_date: date
    interaction_time: str | None = None   # ✅ KEEP STRING
    mode: str
    notes: str
    summary: str