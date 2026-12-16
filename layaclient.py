import json
import requests



# 1. Define server endpoint and API configurations
# If running a self-hosted laya-serve instance locally, the default is usually http://localhost:8000/v1/systemone
LAYA_API_URL = "http://localhost:9931/v1/systemone"
LAYA_API_KEY = "your-api-key-here"  # Replace with your actual Bearer token or key

def processRequest(state: str, questions: str )-> result:

    # 4. Construct the complete payload
    payload = {
        "model": "laya",  # optional depending on self-hosted setup routing
        "state": state,
        "questions": questions
    }

    # 5. Define headers (Laya expects standard JISON content and Bearer authorization)
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {LAYA_API_KEY}"
    }

    try:
        # 6. Dispatch request
        response = requests.post(LAYA_API_URL, headers=headers, json=payload)
        response.raise_for_status()
        
        # 7. Parse output
        result = response.json()
        print("--- Laya Decision Result ---")
        print(json.dumps(result, indent=2))
        
        # Example logic for branching in your software based on calibrated confidence
        answers = result.get("answers", {})       

        return result 
    except requests.exceptions.RequestException as e:
        print(f"API Request Failed: {e}")