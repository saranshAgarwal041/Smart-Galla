import os
import json
from groq import Groq
from google import genai
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

groq_client = Groq(api_key=GROQ_API_KEY)
gemini_client = genai.Client(api_key=GEMINI_API_KEY)

class TransactionSchema(BaseModel):
    customer_name: str
    item: str
    quantity: float
    amount: float
    payment_type: str      # Cash, UPI, or Udhaar
    transaction_type: str  # Sale or Expense

def transcribe_voice(audio_bytes):
    transcription = groq_client.audio.transcriptions.create(
        file=("audio.wav", audio_bytes),
        model="whisper-large-v3",
        language="hi",
        prompt="Raju ko 400 ka chawal udhaar diya, tel, aata, cash, UPI"
    )
    return transcription.text

def parse_entry(user_text):
    prompt = f"""
    Extract retail shop transaction details from this text: '{user_text}'.
    IMPORTANT RULES:
    - Always translate/transliterate 'customer_name' and 'item' into clean English or Roman Hinglish letters (Latin script ONLY, e.g., 'Raju', 'Chawal', 'Tel'). Never output Urdu or Hindi script.
    - If customer name is not mentioned, set it to 'Walk-in'.
    - payment_type must be one of: Cash, UPI, Udhaar.
    - transaction_type must be one of: Sale, Expense.
    """
    response = gemini_client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": TransactionSchema,
        },
    )
    return json.loads(response.text)

def text_to_sql(question):
    prompt = f"""
    You are an SQLite expert. Convert this Hinglish/Hindi/English question into a valid SQLite SELECT query.
    
    Table schema: 
    ledger(id, date, customer_name, item, quantity, amount, payment_type, transaction_type)
    
    IMPORTANT COLUMN VALUES:
    - payment_type ONLY contains: 'Cash', 'UPI', 'Udhaar' (Note: 'udhar' or 'credit' means payment_type = 'Udhaar')
    - transaction_type ONLY contains: 'Sale', 'Expense'
    
    Rules: 
    - Return ONLY raw SQL query, no markdown, no explanation. 
    - Only SELECT queries allowed.
    - When asked about udhaar/credit, always filter using: WHERE payment_type = 'Udhaar'
    
    Question: {question}
    """
    response = gemini_client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    return response.text.strip().replace("```sql", "").replace("```", "").strip()