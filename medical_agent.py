import os
import re
import time
from dotenv import load_dotenv
from google.genai import Client

# --- טעינת המפתח ---
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("המפתח לא נמצא! וודא שקובץ .env מכיל GOOGLE_API_KEY=your_key_here")

client = Client(api_key=api_key)

# --- פונקציות עזר ---
def calculate_bmi(weight_kg, height_m):
    bmi = weight_kg / (height_m ** 2)
    category = "Normal" if 18.5 <= bmi <= 25 else "Out of range"
    return {"bmi": round(bmi, 2), "category": category}

def extract_height_weight(text):
    height_match = re.search(r'(\d+(?:\.\d+)?)\s*m', text)
    weight_match = re.search(r'(\d+(?:\.\d+)?)\s*kg', text)
    height = float(height_match.group(1)) if height_match else None
    weight = float(weight_match.group(1)) if weight_match else None
    return height, weight

# --- קריאת פרומפט מערכת מקובץ ---
with open("system_prompt.txt", "r", encoding="utf-8") as f:
    SYSTEM_PROMPT = f.read().strip()

def run_triage_agent(user_input):
    start_time = time.time()

    height, weight = extract_height_weight(user_input)
    bmi_info = calculate_bmi(weight, height) if height and weight else None
    bmi_text = f"\nUser BMI info: {bmi_info}" if bmi_info else ""
    
    # הנדסת פרומפט: שילוב הקלט עם הוראות המערכת [cite: 124, 129]
    full_prompt = f"{SYSTEM_PROMPT}\n\nUser Input: {user_input}{bmi_text}"

    try:
        # תיקון הקריאה למודל (API Syntax)
        response = client.models.generate_content(
            model="gemini-1.5-flash",  # וודא שהשם מדויק [cite: 536]
            contents=full_prompt
        )

        latency = (time.time() - start_time) * 1000
        output_text = response.text

        # מעקב טוקנים ועלויות (דרישה טכנית 1.1) [cite: 485, 498]
        usage = response.usage_metadata
        prompt_tokens = usage.prompt_token_count
        completion_tokens = usage.candidates_token_count
        estimated_cost = (prompt_tokens * 0.000000075) + (completion_tokens * 0.0000003)

        print("--- תוצאת המיון הרפואי (JSON) ---")
        print(output_text)
        print("-" * 30)
        print(f"Latency: {latency:.2f}ms")
        print(f"Tokens: {usage.total_token_count}")
        print(f"Estimated Cost: ${estimated_cost:.6f}")

    except Exception as e:
        print(f"ERROR: An error occurred: {str(e)}")