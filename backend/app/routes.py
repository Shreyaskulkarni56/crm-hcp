from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .database import SessionLocal
from . import models, schemas
from .agent import run_agent, generate_summary

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/hcp")
def create_hcp(hcp: schemas.HCPCreate, db: Session = Depends(get_db)):
    new_hcp = models.HCP(**hcp.dict())
    db.add(new_hcp)
    db.commit()
    db.refresh(new_hcp)
    return new_hcp

@router.get("/hcp")
def get_all_hcp(db: Session = Depends(get_db)):
    return db.query(models.HCP).all()

@router.get("/hcp/{hcp_id}")
def get_hcp(hcp_id: int, db: Session = Depends(get_db)):
    return db.query(models.HCP).filter(models.HCP.id == hcp_id).first()

# @router.post("/interaction")
# def create_interaction(data: schemas.InteractionCreate, db: Session = Depends(get_db)):
#     new_interaction = models.Interaction(**data.dict())
#     db.add(new_interaction)
#     db.commit()
#     db.refresh(new_interaction)
#     return new_interaction

from datetime import datetime

@router.post("/interaction")
def create_interaction(data: schemas.InteractionCreate, db: Session = Depends(get_db)):

    print("Incoming:", data.dict())

    interaction_time_obj = None
    if data.interaction_time:
        try:
            interaction_time_obj = datetime.strptime(data.interaction_time, "%H:%M").time()
        except ValueError:
            try:
                interaction_time_obj = datetime.strptime(data.interaction_time, "%H:%M:%S").time()
            except ValueError:
                interaction_time_obj = None

    new_interaction = models.Interaction(
        hcp_id=data.hcp_id,
        rep_id=data.rep_id,
        interaction_date=data.interaction_date,
        interaction_time=interaction_time_obj,
        mode=data.mode,
        notes=data.notes,
        summary=data.summary
    )

    db.add(new_interaction)
    db.commit()
    db.refresh(new_interaction)

    return new_interaction

@router.put("/interaction/{interaction_id}")
def edit_interaction(interaction_id: int, data: schemas.InteractionCreate, db: Session = Depends(get_db)):
    interaction = db.query(models.Interaction).filter(models.Interaction.id == interaction_id).first()
    for key, value in data.dict().items():
        setattr(interaction, key, value)
    db.commit()
    db.refresh(interaction)
    return interaction

@router.post("/chat")
def chat_with_agent(data: dict):
    message = data.get("message", "")
    result = run_agent(message)
    return {
        "result": result["result"],
        "action": result["action"],
        "data": result.get("data", {})
    }

@router.post("/ai-summary")
def ai_summary(data: dict):
    text = data.get("text", "")
    if not text:
        return {"summary": ""}
    summary = generate_summary(text)
    return {"summary": summary}