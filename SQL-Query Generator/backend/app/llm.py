# backend/app/llm.py
import os
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from typing import List, Optional
from dotenv import load_dotenv

load_dotenv()

class SQLStructureResponse(BaseModel):
    generated_sql: str
    explanation: str
    affected_tables: List[str]
    risk_level: str
    impact_estimate: str
    warning_message: str
    suggested_tables: Optional[List[str]] = None

def ask_ai_for_sql(user_prompt: str) -> SQLStructureResponse:
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

    # CRITICAL FIX: Explicitly forcing Gemini to add structural newlines (\n) inside the string block
    system_instruction = """
    You are an expert full-stack AI database assistant. Your core directive is to accept natural language questions 
    and translate them into valid SQL queries based on standard relational schemas.
    
    STRICT FORMATTING RULE FOR 'generated_sql':
    Do NOT output the SQL query in a single line. You MUST format the query with line breaks (\n) and proper spacing.
    Every major clause like SELECT, FROM, JOIN, WHERE, GROUP BY, ORDER BY must start on a NEW line.
    
    Example Output Format:
    SELECT \n  column1, \n  column2 \nFROM table \nWHERE condition;

    Evaluate risk metrics:
    - Queries pulling logs/reads are 'Low' risk.
    - Updates/Inserts are 'Medium' risk.
    - Destructive deletions/Drops/Truncates are 'High' risk.
    """

    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type="application/json",
            response_schema=SQLStructureResponse,
            temperature=0.1
        ),
    )

    return SQLStructureResponse.model_validate_json(response.text)