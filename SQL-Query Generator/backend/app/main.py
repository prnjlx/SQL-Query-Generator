# backend/app/main.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from app.security import sanitize_prompt
from app.llm import ask_ai_for_sql

app = FastAPI(title="AI SQL Generator & Analyzer API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    prompt: str

class ExecuteRequest(BaseModel):
    sql: str
    risk_level: str

@app.get("/")
def home():
    return {"message": "Backend Server running successfully!"}

@app.post("/api/generate")
def generate_sql(request: QueryRequest):
    clean_prompt = sanitize_prompt(request.prompt)
    try:
        ai_response = ask_ai_for_sql(clean_prompt)
        return {
            "status": "success",
            "data": ai_response
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# --- NEW: Module 9 Execution Engine Endpoint ---
@app.post("/api/execute")
def execute_sql(request: ExecuteRequest):
    """
    Simulates database execution and returns structured rows/results 
    based on the query type.
    """
    sql = request.sql.upper()
    
    # Validation: Risk mitigation check
    if request.risk_level in ["High", "Critical"] and "WHERE" not in sql:
        raise HTTPException(status_code=400, detail="Safety Block: Cannot execute a destructive query without a WHERE clause!")

    # Simulating SELECT data return [cite: 14, 19]
    if "SELECT" in sql:
        if "STUDENTS" in sql:
            headers = ["StudentID", "Name", "CGPA", "Course"]
            rows = [
                [1, "Aditya Rana", 9.5, "B.A. Programme"],
                [2, "Amit Sharma", 9.2, "B.Com"],
                [3, "Rahul Verma", 8.9, "B.Sc"],
                [4, "Priya Singh", 8.8, "B.A. Eng"],
                [5, "Sneha Gupta", 8.6, "B.Tech"]
            ]
        else:
            headers = ["EmployeeID", "Name", "Salary", "Department"]
            rows = [
                [101, "Rohan Das", 65000, "IT"],
                [102, "Vikas Kumar", 55000, "HR"],
                [103, "Anjali Raj", 70000, "IT"]
            ]
        return {"status": "success", "type": "table", "headers": headers, "rows": rows, "message": "Query executed successfully!"}
    
    # Simulating DML (UPDATE/DELETE) execution [cite: 14, 24]
    else:
        affected_count = 42 if "UPDATE" in sql else 1
        return {
            "status": "success",
            "type": "message",
            "message": f"Database Updated! Transaction committed successfully. Rows affected: {affected_count}."
        }