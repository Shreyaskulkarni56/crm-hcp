import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, END
from typing import TypedDict, List

load_dotenv()

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY")
)

SYSTEM_PROMPT = """You are an AI assistant for a Healthcare CRM system.
You help field sales representatives log, edit, summarize, and manage their interactions with Healthcare Professionals (HCPs).
When a user describes an interaction, extract key details and respond helpfully.
Keep responses concise and professional."""

class AgentState(TypedDict):
    messages: List[str]
    action: str
    result: str
    data: dict

def generate_summary(text: str) -> str:
    response = llm.invoke([
        SystemMessage(content="You are a CRM assistant. Summarize this HCP interaction in 2-3 concise lines."),
        HumanMessage(content=text)
    ])
    return response.content

def chat_with_llm(message: str) -> str:
    response = llm.invoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=message)
    ])
    return response.content

import json
from datetime import date, datetime
from .database import SessionLocal
from . import models

def log_interaction_tool(state: AgentState) -> AgentState:
    user_msg = state['messages'][-1]
    today = date.today().isoformat()
    
    # Dynamically fetch HCPs to avoid hardcoding IDs
    db = SessionLocal()
    hcp_list = db.query(models.HCP).all()
    hcp_context = ", ".join([f"ID {h.id}: {h.name}" for h in hcp_list])
    
    prompt = f"""You are a data extraction assistant for an HCP CRM.
Extract interaction details from the user's message. 
Return EXACTLY a valid JSON object WITH NO markdown formatting, no backticks, just the raw JSON string.
Schema required:
{{
  "hcp_id": 1, 
  "hcp_name": "Dr. Name",
  "interaction_date": "YYYY-MM-DD",
  "interaction_time": "HH:MM" or null,
  "interaction_type": "Meeting" | "Call" | "Email" | "Conference",
  "notes": "..."
}}
Note: Today is {today}. If no date is mentioned, use today's date. Default interaction_type to "Meeting" if not specified.
Match the doctor's name from the message to the database list: [{hcp_context}]. 
If the doctor is NOT in the list, set "hcp_id" to 0 and put the new name in "hcp_name". 
If the doctor IS in the list, use their exact integer ID.
User Message: {user_msg}
"""
    response = llm.invoke([HumanMessage(content=prompt)])
    
    try:
        clean_json = response.content.strip().strip('`').removeprefix('json\n').strip()
        data = json.loads(clean_json)
        
        interaction_time_obj = None
        if data.get("interaction_time"):
            try:
                interaction_time_obj = datetime.strptime(data.get("interaction_time"), "%H:%M").time()
            except ValueError:
                pass
                
        # 🌟 MAGICAL AI DOCTOR CREATION TRICK
        assigned_hcp_id = data.get("hcp_id", 1)
        magic_notice = ""
        
        if assigned_hcp_id == 0:
            new_name = data.get("hcp_name", "Unknown Dr.")
            # Duplicate specific check based on name!
            existing_hcp = db.query(models.HCP).filter(models.HCP.name.ilike(f"%{new_name}%")).first()
            if existing_hcp:
                # The user explicitly asked to create a name that's taken
                reply = f"⚠️ The name '{new_name}' is already taken in the database, avoiding duplicate values! Interaction aborted."
                state["result"] = reply
                state["action"] = "duplicate_aborted"
                state["data"] = {}
                db.close()
                return state
            else:
                # Totally new doctor! Create them magically.
                new_hcp = models.HCP(name=new_name, specialization="General", hospital="Added via AI Agent", city="", contact="")
                db.add(new_hcp)
                db.commit()
                db.refresh(new_hcp)
                assigned_hcp_id = new_hcp.id
                data["hcp_id"] = assigned_hcp_id  # Update payload so Frontend Dropdown can see it
                magic_notice = f" 🎩 (Magically created new profile for {new_name} and instantly fetched it!)"
                
        # Generate short summary
        summary_text = generate_summary(data.get("notes", ""))
        
        new_int = models.Interaction(
            hcp_id=assigned_hcp_id,
            rep_id=1,
            interaction_date=data.get("interaction_date", today),
            interaction_time=interaction_time_obj,
            mode="chat",
            notes=data.get("notes", ""),
            summary=summary_text
        )
        db.add(new_int)
        db.commit()
        db.close()
        
        reply = f"✅ Interaction automatically logged! (HCP ID: {assigned_hcp_id}, Date: {data.get('interaction_date')}){magic_notice}"
        state["data"] = data
    except Exception as e:
        reply = f"I tried to log your interaction but had trouble understanding the exact details. Result: {response.content}"
        state["data"] = {}

    state["result"] = reply
    state["action"] = "logged"
    return state

def edit_interaction_tool(state: AgentState) -> AgentState:
    user_msg = state['messages'][-1]
    today = date.today().isoformat()
    
    db = SessionLocal()
    hcp_list = db.query(models.HCP).all()
    hcp_context = ", ".join([f"ID {h.id}: {h.name}" for h in hcp_list])
    
    prompt = f"""You are a data extraction assistant. The user wants to CHNAGE or EDIT an ongoing interaction.
Extract the new details from the user's message. 
Return EXACTLY a valid JSON object WITH NO markdown, just the raw JSON string.
Provide ONLY the fields the user wants to change, or provide everything if you can infer it.
Schema:
{{
  "hcp_id": 1, 
  "hcp_name": "Dr. Name",
  "interaction_date": "YYYY-MM-DD",
  "interaction_time": "HH:MM" or null,
  "interaction_type": "Meeting", "Call", "Email", or "Conference",
  "notes": "..."
}}
Note: database list: [{hcp_context}].
If the doctor is new, "hcp_id": 0.
User Message: {user_msg}
"""
    response = llm.invoke([HumanMessage(content=prompt)])
    try:
        clean_json = response.content.strip().strip('`').removeprefix('json\n').strip()
        data = json.loads(clean_json)
        
        # Check if new doctor needs to be created dynamically
        assigned_hcp_id = data.get("hcp_id")
        magic_notice = ""
        if assigned_hcp_id == 0:
            new_name = data.get("hcp_name", "Unknown Dr.")
            existing_hcp = db.query(models.HCP).filter(models.HCP.name.ilike(f"%{new_name}%")).first()
            if not existing_hcp:
                new_hcp = models.HCP(name=new_name, specialization="General", hospital="Added via AI Agent", city="", contact="")
                db.add(new_hcp)
                db.commit()
                db.refresh(new_hcp)
                data["hcp_id"] = new_hcp.id
                magic_notice = f" 🎩 (Created new profile for {new_name})"
            else:
                data["hcp_id"] = existing_hcp.id
                
        reply = f"✅ Extracted changes and populated form.{magic_notice} Please review manually before logging."
        state["data"] = data
    except Exception:
        reply = "I couldn't process those changes. Make sure to specify the exact fields to update."
        state["data"] = {}
        
    db.close()
    state["result"] = reply
    state["action"] = "edited"
    return state

def fetch_hcp_tool(state: AgentState) -> AgentState:
    reply = chat_with_llm(f"The user wants to fetch HCP profile info: {state['messages'][-1]}. Respond helpfully.")
    state["result"] = reply
    state["action"] = "fetched"
    return state

def schedule_followup_tool(state: AgentState) -> AgentState:
    reply = chat_with_llm(f"The user wants to schedule a follow-up: {state['messages'][-1]}. Confirm the follow-up details.")
    state["result"] = reply
    state["action"] = "scheduled"
    return state

def summarize_tool(state: AgentState) -> AgentState:
    summary = generate_summary(state["messages"][-1])
    state["result"] = summary
    state["action"] = "summarized"
    return state

def route_agent(state: AgentState) -> str:
    msg = state["messages"][-1].lower()
    if "edit" in msg or "update" in msg or "change" in msg:
        return "edit"
    elif "fetch" in msg or "profile" in msg or "who is" in msg:
        return "fetch"
    elif "follow" in msg or "schedule" in msg or "next meeting" in msg:
        return "schedule"
    elif "summarize" in msg or "summary" in msg:
        return "summarize"
    else:
        return "log"

graph = StateGraph(AgentState)
graph.add_node("log", log_interaction_tool)
graph.add_node("edit", edit_interaction_tool)
graph.add_node("fetch", fetch_hcp_tool)
graph.add_node("schedule", schedule_followup_tool)
graph.add_node("summarize", summarize_tool)

graph.set_conditional_entry_point(route_agent, {
    "log": "log",
    "edit": "edit",
    "fetch": "fetch",
    "schedule": "schedule",
    "summarize": "summarize"
})

graph.add_edge("log", END)
graph.add_edge("edit", END)
graph.add_edge("fetch", END)
graph.add_edge("schedule", END)
graph.add_edge("summarize", END)

agent = graph.compile()

def run_agent(message: str) -> dict:
    result = agent.invoke({
        "messages": [message],
        "action": "",
        "result": "",
        "data": {}
    })
    return result