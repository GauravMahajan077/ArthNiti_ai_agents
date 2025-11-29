# # src/main.py
# from fastapi import FastAPI, BackgroundTasks
# from pydantic import BaseModel
# from src.cli import load_input, run_for_user

# app = FastAPI(title="ArthNiti Batch API")

# # Simple defaults (override via env or edit)
# USERS_CSV = "data/users.csv"
# TX_CSV = "data/transactions.csv"
# LOANS_CSV = "data/loans.csv"

# class ProcessRequest(BaseModel):
#     user_id: str

# @app.post("/process_user")
# def process_user(req: ProcessRequest, bg: BackgroundTasks):
#     users, tx, loans = load_input(USERS_CSV, TX_CSV, LOANS_CSV)
#     bg.add_task(run_for_user, req.user_id, users, tx, loans)
#     return {"status": "scheduled", "user_id": req.user_id}
#this above code is old version dont consider it


# src/main.py
import os
import time
import json
import pandas as pd
from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from src.cli import load_input, run_for_user
from src.agents.credit_score import compute_credit_score
from src.agents.risk_agent import assess_risk
from src.agents.loan_agent import pick_best_loan
from src.agents.mts_score import get_mts_score
from src.agents.data_agent import DataAgent
from src.agents.smart_coach import SmartCoach
from src.agents.orchestrator import Orchestrator
import hashlib

app = FastAPI(title="ArthNiti Batch API (with UI)")

# Config - default paths (adjust if you placed files elsewhere)
USERS_CSV = os.getenv("USERS_CSV", "data/users.csv")
TX_CSV = os.getenv("TX_CSV", "data/transactions.csv")
LOANS_CSV = os.getenv("LOANS_CSV", "data/loans.csv")
REPORT_DIR = os.getenv("REPORT_DIR", "reports")
DB_PATH = os.getenv("ARTHNITI_DB_PATH", "arthniti_batch.db")

# Global orchestrator instance
orchestrator: Optional[Orchestrator] = None

# Simple in-memory session store (in production, use Redis or database)
sessions = {}

def validate_session(session_token: str):
    """Validate session token and return user info"""
    print(f"Validating session token: {session_token}")
    if not session_token:
        raise HTTPException(status_code=401, detail="Session token required")
    
    if session_token not in sessions:
        print(f"Session token not found in sessions: {list(sessions.keys())}")
        raise HTTPException(status_code=401, detail="Invalid session token")
    
    # Check if session expired (24 hours)
    session = sessions[session_token]
    if time.time() - session["created_at"] > 24 * 3600:
        del sessions[session_token]
        raise HTTPException(status_code=401, detail="Session expired")
    
    print(f"Session validated for user: {session}")
    return session

# allow CORS for local dev (adjust origins in production)
@app.on_event("startup")
def startup_event():
    """Initialize orchestrator on startup."""
    global orchestrator
    try:
        orchestrator = Orchestrator()
        print("Orchestrator initialized successfully")
    except Exception as e:
        print(f"Failed to initialize orchestrator: {e}")

@app.on_event("shutdown")
def shutdown_event():
    """Clean up orchestrator on shutdown."""
    global orchestrator
    if orchestrator:
        orchestrator.stop_monitoring()
        print("Orchestrator shut down")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # in prod set explicit origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ProcessRequest(BaseModel):
    user_id: str

class LoginRequest(BaseModel):
    aadhaar_number: str
    pan_number: str
    password: str

@app.post("/process_user")
def process_user(req: ProcessRequest, bg: BackgroundTasks):
    """
    Trigger processing for a user in the background.
    Returns immediately with 'scheduled' response.
    """
    # validate data files exist
    if not (os.path.exists(USERS_CSV) and os.path.exists(TX_CSV) and os.path.exists(LOANS_CSV)):
        raise HTTPException(status_code=500, detail="Data files missing on server (check data/ folder).")
    users, tx, loans = load_input(USERS_CSV, TX_CSV, LOANS_CSV)
    
    # Find user
    user_row = users[users['user_id']==req.user_id]
    if user_row.empty:
        # If not found, try to find by user_number (u1, u2, etc.)
        if req.user_id.startswith('u'):
            try:
                user_num_str = req.user_id[1:]
                user_row = users[users['user_number']==user_num_str]
            except (ValueError, IndexError):
                pass
        else:
            try:
                user_num_str = req.user_id
                user_row = users[users['user_number']==user_num_str]
            except ValueError:
                pass
    if user_row.empty:
        raise HTTPException(status_code=404, detail=f"User {req.user_id} not found.")
    
    # schedule background job
    bg.add_task(run_for_user, req.user_id, users, tx, loans)
    return {"status": "scheduled", "user_id": req.user_id}

@app.get("/report/{user_id}")
def get_report(user_id: str):
    """
    Return the generated report JSON for a user, if present.
    The UI will poll this endpoint to determine when the report is ready.
    """
    report_path = os.path.join(REPORT_DIR, f"{user_id}.json")
    if not os.path.exists(report_path):
        raise HTTPException(status_code=404, detail="Report not found")
    try:
        with open(report_path, "r") as f:
            data = json.load(f)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read report: {e}")

@app.get("/health")
def health():
    return {"status":"ok", "time": int(time.time())}

@app.get("/")
def serve_ui():
    """Serve the main UI page"""
    import os
    ui_path = os.path.join(os.path.dirname(__file__), "..", "ui", "index.html")
    if os.path.exists(ui_path):
        with open(ui_path, "r", encoding="utf-8") as f:
            content = f.read()
        return content
    else:
        raise HTTPException(status_code=404, detail="UI file not found")

@app.post("/login")
def login(req: LoginRequest):
    """
    Authenticate user with Aadhaar, PAN, and password.
    Returns user information and session token if authenticated.
    """
    try:
        # Connect to database
        import sqlite3
        import hashlib
        
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Find user by Aadhaar and PAN
        cursor.execute("""
            SELECT user_id, full_name, email, phone, monthly_income
            FROM users 
            WHERE aadhaar_number = ? AND pan_number = ?
        """, (req.aadhaar_number, req.pan_number))
        
        user_row = cursor.fetchone()
        conn.close()
        
        if not user_row:
            raise HTTPException(status_code=401, detail="Invalid Aadhaar or PAN number")
        
        # Verify password
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT password_hash 
            FROM users 
            WHERE aadhaar_number = ? AND pan_number = ?
        """, (req.aadhaar_number, req.pan_number))
        
        stored_hash = cursor.fetchone()[0]
        conn.close()
        
        # Hash the provided password and compare
        provided_hash = hashlib.sha256(req.password.encode()).hexdigest()
        if stored_hash != provided_hash:
            raise HTTPException(status_code=401, detail="Invalid password")
        
        # Extract user data
        user_id, full_name, email, phone, monthly_income = user_row
        
        # Find user_number from CSV (since it's needed for transaction linking)
        users_df, tx_df, loans_df = load_input(USERS_CSV, TX_CSV, LOANS_CSV)
        csv_user = users_df[users_df['user_id'] == user_id]
        user_number = csv_user['user_number'].iloc[0] if not csv_user.empty else "0"
        
        # Create session token (simple version - in production use JWT)
        import uuid
        session_token = str(uuid.uuid4())
        sessions[session_token] = {
            "user_id": user_id,
            "user_number": user_number,
            "created_at": time.time()
        }
        
        # Return user info without sensitive data
        return {
            "authenticated": True,
            "session_token": session_token,
            "user_id": user_id,
            "full_name": full_name,
            "email": email,
            "phone": phone,
            "user_number": user_number
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Authentication failed: {e}")

class AgentResultRequest(BaseModel):
    user_id: str
    session_token: str = None  # Optional for authenticated sessions

class FullFinancialReportRequest(BaseModel):
    user_id: str
    session_token: str = None  # Optional for authenticated sessions

@app.post("/agent/credit_score")
def get_credit_score(req: AgentResultRequest):
    """
    Return credit score for a user without generating full report.
    """
    try:
        # validate data files exist
        if not (os.path.exists(USERS_CSV) and os.path.exists(TX_CSV) and os.path.exists(LOANS_CSV)):
            raise HTTPException(status_code=500, detail="Data files missing on server (check data/ folder).")
        
        users, tx, loans = load_input(USERS_CSV, TX_CSV, LOANS_CSV)
        
        # Find user
        user_row = users[users['user_id']==req.user_id]
        if user_row.empty:
            # If not found, try to find by user_number (u1, u2, etc.)
            if req.user_id.startswith('u'):
                try:
                    user_num_str = req.user_id[1:]
                    user_row = users[users['user_number']==user_num_str]
                except (ValueError, IndexError):
                    pass
            else:
                try:
                    user_num_str = req.user_id
                    user_row = users[users['user_number']==user_num_str]
                except ValueError:
                    pass
        if user_row.empty:
            raise HTTPException(status_code=404, detail=f"User {req.user_id} not found.")
        
        user_row = user_row.iloc[0]
        monthly_income = float(user_row.get('monthly_income') or 0)
        
        # Match transactions
        user_txs = tx[tx['user_id'] == user_row['user_id']].copy()
        
        # Compute credit score
        score_out = compute_credit_score(user_txs, monthly_income)
        
        return {
            "user_id": req.user_id,
            "credit_score": score_out['score'],
            "details": score_out.get('details'),
            "name": user_row.get('name') or user_row.get('full_name')
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to compute credit score: {e}")

@app.post("/agent/risk")
def get_risk_assessment(req: AgentResultRequest):
    """
    Return risk assessment for a user based on their credit score.
    """
    try:
        # First get credit score
        # validate data files exist
        if not (os.path.exists(USERS_CSV) and os.path.exists(TX_CSV) and os.path.exists(LOANS_CSV)):
            raise HTTPException(status_code=500, detail="Data files missing on server (check data/ folder).")
        
        users, tx, loans = load_input(USERS_CSV, TX_CSV, LOANS_CSV)
        
        # Find user
        user_row = users[users['user_id']==req.user_id]
        if user_row.empty:
            # If not found, try to find by user_number (u1, u2, etc.)
            if req.user_id.startswith('u'):
                try:
                    user_num_str = req.user_id[1:]
                    user_row = users[users['user_number']==user_num_str]
                except (ValueError, IndexError):
                    pass
            else:
                try:
                    user_num_str = req.user_id
                    user_row = users[users['user_number']==user_num_str]
                except ValueError:
                    pass
        if user_row.empty:
            raise HTTPException(status_code=404, detail=f"User {req.user_id} not found.")
        
        user_row = user_row.iloc[0]
        monthly_income = float(user_row.get('monthly_income') or 0)
        
        # Match transactions
        user_txs = tx[tx['user_id'] == user_row['user_id']].copy()
        
        # Compute credit score first
        score_out = compute_credit_score(user_txs, monthly_income)
        score = score_out['score']
        
        # Assess risk
        risk_out = assess_risk(score, user_txs)
        
        return {
            "user_id": req.user_id,
            "credit_score": score,
            "risk": risk_out,
            "name": user_row.get('name') or user_row.get('full_name')
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to assess risk: {e}")

@app.post("/agent/loan")
def get_loan_recommendation(req: AgentResultRequest):
    """
    Return loan recommendation for a user.
    """
    try:
        # validate data files exist
        if not (os.path.exists(USERS_CSV) and os.path.exists(TX_CSV) and os.path.exists(LOANS_CSV)):
            raise HTTPException(status_code=500, detail="Data files missing on server (check data/ folder).")
        
        users, tx, loans = load_input(USERS_CSV, TX_CSV, LOANS_CSV)
        
        # Find user
        user_row = users[users['user_id']==req.user_id]
        if user_row.empty:
            # If not found, try to find by user_number (u1, u2, etc.)
            if req.user_id.startswith('u'):
                try:
                    user_num_str = req.user_id[1:]
                    user_row = users[users['user_number']==user_num_str]
                except (ValueError, IndexError):
                    pass
            else:
                try:
                    user_num_str = req.user_id
                    user_row = users[users['user_number']==user_num_str]
                except ValueError:
                    pass
        if user_row.empty:
            raise HTTPException(status_code=404, detail=f"User {req.user_id} not found.")
        
        user_row = user_row.iloc[0]
        monthly_income = float(user_row.get('monthly_income') or 0)
        
        # Match transactions
        user_txs = tx[tx['user_id'] == user_row['user_id']].copy()
        
        # Compute credit score first
        score_out = compute_credit_score(user_txs, monthly_income)
        score = score_out['score']
        
        # Get loan recommendation
        profile = {"score": score, "monthly_income": monthly_income, "txs_df": user_txs}
        loan_out = pick_best_loan(profile, loans)
        
        return {
            "user_id": req.user_id,
            "credit_score": score,
            "loan_recommendation": loan_out,
            "name": user_row.get('name') or user_row.get('full_name')
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get loan recommendation: {e}")

@app.post("/agent/mts")
def get_mts_score_endpoint(req: AgentResultRequest):
    """
    Return MTS (Meaningful Transaction Score) for a user.
    """
    try:
        print(f"MTS endpoint called with user_id: {req.user_id}, session_token: {req.session_token}")
        
        # Validate session if provided
        user_id = req.user_id
        if req.session_token:
            session = validate_session(req.session_token)
            user_id = session["user_id"]
            print(f"Using session user_id: {user_id}")
        
        # validate data files exist
        if not (os.path.exists(USERS_CSV) and os.path.exists(TX_CSV) and os.path.exists(LOANS_CSV)):
            raise HTTPException(status_code=500, detail="Data files missing on server (check data/ folder).")
        
        users, tx, loans = load_input(USERS_CSV, TX_CSV, LOANS_CSV)
        print(f"Loaded data - users: {len(users)}, tx: {len(tx)}, loans: {len(loans)}")
        
        # Find user
        user_row = users[users['user_id']==user_id]
        if user_row.empty:
            # If not found, try to find by user_number (u1, u2, etc.)
            if user_id.startswith('u'):
                try:
                    user_num_str = user_id[1:]
                    user_row = users[users['user_number']==user_num_str]
                except (ValueError, IndexError):
                    pass
            else:
                try:
                    user_num_str = user_id
                    user_row = users[users['user_number']==user_num_str]
                except ValueError:
                    pass
        if user_row.empty:
            raise HTTPException(status_code=404, detail=f"User {user_id} not found.")
        
        user_row = user_row.iloc[0]
        print(f"Found user: {user_row['full_name']}")
        
        # Match transactions
        user_txs = tx[tx['user_id'] == user_row['user_id']].copy()
        print(f"Found {len(user_txs)} transactions for user")
        
        # Compute MTS score
        mts_out = get_mts_score(user_row, user_txs)
        print(f"MTS computed: {mts_out.get('value')}")
        
        return {
            "user_id": user_id,
            "mts_score": mts_out.get('value'),
            "source": mts_out.get('source'),
            "details": mts_out.get('mts_details'),
            "name": user_row.get('name') or user_row.get('full_name')
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in MTS endpoint: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to compute MTS score: {e}")

@app.post("/agent/full_report")
def get_full_financial_report(req: FullFinancialReportRequest):
    """
    Return a full consolidated financial report for a user using the DataAgent.
    """
    try:
        print(f"Full report endpoint called with user_id: {req.user_id}, session_token: {req.session_token}")
        
        # Validate session if provided
        user_id = req.user_id
        if req.session_token:
            session = validate_session(req.session_token)
            user_id = session["user_id"]
            print(f"Using session user_id: {user_id}")
        
        # validate data files exist
        if not (os.path.exists(USERS_CSV) and os.path.exists(TX_CSV) and os.path.exists(LOANS_CSV)):
            raise HTTPException(status_code=500, detail="Data files missing on server (check data/ folder).")
        
        users, tx, loans = load_input(USERS_CSV, TX_CSV, LOANS_CSV)
        print(f"Loaded data - users: {len(users)}, tx: {len(tx)}, loans: {len(loans)}")
        
        # Use DataAgent to collect all user data
        data_agent = DataAgent()
        full_report = data_agent.collect_user_data(user_id, users, tx, loans)
        print(f"Full report generated for user: {user_id}")
        
        return full_report
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in full report endpoint: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to generate full financial report: {e}")

@app.get("/notifications/{user_id}")
def get_notifications(user_id: str):
    """
    Return notifications for a user.
    """
    try:
        # Connect to database
        import sqlite3
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Get notifications for user
        cursor.execute("""
            SELECT id, kind, when_ts, message, created_at
            FROM notifications 
            WHERE user_id = ? AND sent = 0
            ORDER BY when_ts ASC
        """, (user_id,))
        
        notifications = cursor.fetchall()
        conn.close()
        
        # Format notifications
        result = []
        for notification in notifications:
            result.append({
                "id": notification[0],
                "kind": notification[1],
                "when_ts": notification[2],
                "message": notification[3],
                "created_at": notification[4]
            })
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch notifications: {e}")

@app.post("/agent/smart_coach")
def get_smart_coaching(req: FullFinancialReportRequest):
    """
    Return personalized financial coaching for a user using the SmartCoach.
    """
    try:
        print(f"Smart coach endpoint called with user_id: {req.user_id}, session_token: {req.session_token}")
        
        # Validate session if provided
        user_id = req.user_id
        if req.session_token:
            session = validate_session(req.session_token)
            user_id = session["user_id"]
            print(f"Using session user_id: {user_id}")
        
        # validate data files exist
        if not (os.path.exists(USERS_CSV) and os.path.exists(TX_CSV) and os.path.exists(LOANS_CSV)):
            raise HTTPException(status_code=500, detail="Data files missing on server (check data/ folder).")
        
        users, tx, loans = load_input(USERS_CSV, TX_CSV, LOANS_CSV)
        print(f"Loaded data - users: {len(users)}, tx: {len(tx)}, loans: {len(loans)}")
        
        # First get full financial report using DataAgent
        data_agent = DataAgent()
        full_report = data_agent.collect_user_data(user_id, users, tx, loans)
        print(f"Full report generated for user: {user_id}")
        
        # Then process with SmartCoach
        smart_coach = SmartCoach()
        coaching = smart_coach.process_user_data(full_report)
        print(f"Smart coaching generated for user: {user_id}")
        
        return coaching
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in smart coach endpoint: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to generate smart coaching: {e}")

@app.post("/orchestrator/workflow")
def run_orchestrated_workflow(req: FullFinancialReportRequest):
    """
    Run a complete orchestrated workflow through all agents for a user.
    """
    global orchestrator
    if not orchestrator:
        raise HTTPException(status_code=500, detail="Orchestrator not initialized")
    
    try:
        print(f"Orchestrated workflow called with user_id: {req.user_id}, session_token: {req.session_token}")
        
        # Validate session if provided
        user_id = req.user_id
        if req.session_token:
            session = validate_session(req.session_token)
            user_id = session["user_id"]
            print(f"Using session user_id: {user_id}")
        
        # validate data files exist
        if not (os.path.exists(USERS_CSV) and os.path.exists(TX_CSV) and os.path.exists(LOANS_CSV)):
            raise HTTPException(status_code=500, detail="Data files missing on server (check data/ folder).")
        
        users, tx, loans = load_input(USERS_CSV, TX_CSV, LOANS_CSV)
        print(f"Loaded data - users: {len(users)}, tx: {len(tx)}, loans: {len(loans)}")
        
        # Run orchestrated workflow
        import asyncio
        result = asyncio.run(orchestrator.orchestrate_user_workflow(user_id, users, tx, loans))
        print(f"Orchestrated workflow completed for user: {user_id}")
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in orchestrated workflow: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to run orchestrated workflow: {e}")

@app.get("/orchestrator/status")
def get_orchestrator_status():
    """
    Get current orchestrator status and system health.
    """
    global orchestrator
    if not orchestrator:
        raise HTTPException(status_code=500, detail="Orchestrator not initialized")
    
    try:
        import asyncio
        status = asyncio.run(orchestrator.get_system_status())
        return status
    except Exception as e:
        print(f"Error getting orchestrator status: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get orchestrator status: {e}")

@app.get("/orchestrator/health")
def get_system_health():
    """
    Get system health checks from the orchestrator.
    """
    global orchestrator
    if not orchestrator:
        raise HTTPException(status_code=500, detail="Orchestrator not initialized")
    
    try:
        # Return a simplified health response for now
        return {
            "status": "healthy",
            "timestamp": int(time.time()),
            "components": {
                "orchestrator": "running",
                "system": "accessible"
            }
        }
    except Exception as e:
        print(f"Error running health checks: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to run health checks: {e}")
