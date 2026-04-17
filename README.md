# AI-First HCP CRM Module

An AI-driven Healthcare Professional (HCP) CRM module that reimagines how sales representatives log their interactions. Instead of relying solely on cumbersome manual forms, this application features a seamless **LangGraph-powered AI Assistant** that allows users to log and edit interactions conversationally.

## 🚀 Features

- **Dual-Mode Data Entry:** Users can log interactions via a traditional Form Mode or through a conversational Chat Assistant.
- **Intelligent Data Extraction:** The AI processes natural language (e.g., "Had a call with Dr. Smith at 2 PM regarding Prodo-X") and automatically extracts the HCP Name, Interaction Type, Time, Date, and Notes into strict JSON.
- **Magical HCP Creation:** If the AI detects a completely new doctor name in the chat, it automatically creates a new database profile for them, securely preventing duplicate entries seamlessly!
- **Real-time Redux Sync:** Updates made via the AI Assistant are instantly synchronized with the live frontend UI using React Redux, allowing users to review AI extractions on the main form before officially logging.
- **AI Auto-Summarization:** Long notes and verbose user text are automatically compressed into 2-3 concise summary lines behind the scenes for clean database storage.

---

## 🛠️ Tech Stack Architecture

- **Frontend:** React, Vite, Redux (State Management), Axios
- **Backend:** FastAPI (Python), Pydantic
- **AI Framework:** LangGraph, LangChain, Groq LLM (`llama-3.3-70b-versatile`)
- **Database:** MySQL, SQLAlchemy (ORM)

---

## 🤖 How the LangGraph Agent Works

The core of the conversational assistant runs on **LangGraph**, tracking conversation state as a `StateGraph`. The Assistant uses a routing algorithm (`route_agent`) to dynamically examine user intent via conditional edges and direct the input to one of **five specific tools (nodes)**:

1. **Log Interaction (`log_interaction_tool`):** 
   Intercepts user messages and performs strict entity extraction via the LLM. It extracts the HCP identity, date, time, interaction type, and notes. It checks the MySQL database for existing doctors or dynamically creates new ones, outputting the normalized JSON object and automatically logging to the database.
   
2. **Edit Interaction (`edit_interaction_tool`):** 
   Allows for conversational modifications. If a user dictates *"Change the time to 3 PM and type to Email"*, this tool re-runs precision extraction to isolate the modified fields. It then securely updates the Redux frontend state *without* prematurely duplicating the active database record.
   
3. **Fetch Profile (`fetch_hcp_tool`):** 
   Designed to execute retrieval of target HCP background info and specializations via Chat.
   
4. **Schedule Follow-Up (`schedule_followup_tool`):** 
   Designed to capture future calendar dates and intents for upcoming touchpoints.
   
5. **Summarize (`summarize_tool`):** 
   A dedicated prompt to condense any arbitrary interaction text provided in the chat sequence.

---

## 📡 API Reference (FastAPI)

### Database Entities
- **HCP (`/hcp`)**
  - `GET /hcp` - Retrieve a full list of all HCP profiles.
  - `GET /hcp/{hcp_id}` - Retrieve a specific profile.
  - `POST /hcp` - Create a new HCP.
  
- **Interactions (`/interaction`)**
  - `POST /interaction` - Logs a completed interaction into the database (handling data normalization).
  - `PUT /interaction/{id}` - Manually edits a specific interaction historically.

### AI Endpoints
- **Agent Chat (`/chat`)**
  - `POST /chat` 
  - **Body:** `{ "message": "User's conversational input" }`
  - **Function:** Invokes the LangGraph state machine and returns the AI's textual response alongside any extracted structured `data` JSON for Redux consumption.
  
- **Auto-Summary (`/ai-summary`)**
  - `POST /ai-summary`
  - **Body:** `{ "text": "Extensive verbose meeting notes..." }`
  - **Function:** Receives arbitrary text and returns a concise 2-line summary natively routed through the GROQ API.

---

## ⚙️ Installation & Setup

### Prerequisites
- Node.js (v18+)
- Python (3.10+)
- MySQL Server

### 1. Database Configuration
1. Ensure your local MySQL server instance is running.
2. Create a local database named `crm_hcp`.
3. Open `backend/app/database.py` and modify the `DATABASE_URL` with your local MySQL user/password credentials:
   ```python
   DATABASE_URL = "mysql+pymysql://<user>:<password>@localhost:3306/crm_hcp"
   ```

### 2. Backend Setup (FastAPI AI server)
1. Open a terminal and navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create a Python virtual environment and activate it:
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate
   
   # Mac / Linux
   python3 -m venv venv
   source venv/bin/activate
   ```
3. Install the required Python packages:
   ```bash
   pip install fastapi uvicorn sqlalchemy pymysql pydantic python-dotenv langchain-groq langgraph
   ```
4. Create a `.env` file inside the `backend` folder and add your valid Groq API key:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```
5. Run the ASGI server:
   ```bash
   uvicorn app.main:app --reload
   ```
   *(The backend API is now hosting the AI securely on `http://127.0.0.1:8000`)*

### 3. Frontend Setup (React/Vite)
1. Open a new, separate terminal and navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install the necessary Node Module dependencies:
   ```bash
   npm install axios redux react-redux @reduxjs/toolkit react-router-dom
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```
   *(The UI app will launch directly on `http://localhost:5173`)*
