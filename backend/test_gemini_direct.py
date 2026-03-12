import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get API key
API_KEY = os.getenv("GOOGLE_API_KEY")
if not API_KEY:
    raise RuntimeError("Missing GOOGLE_API_KEY in environment (.env).")

# API endpoint and headers
url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-pro:generateContent?key={API_KEY}"
headers = {
    'Content-Type': 'application/json',
}

# Test prompt
data = {
    "contents": [{
        "parts": [{"text": "Hello! How are you?"}]
    }]
}

# Make the request
try:
    print("Sending request to Gemini API...")
    response = requests.post(url, headers=headers, json=data)
    response.raise_for_status()  # Raise an exception for HTTP errors
    print("\nResponse:")
    print(response.json())
    
except requests.exceptions.HTTPError as http_err:
    print(f"\nHTTP Error: {http_err}")
    print(f"Status Code: {response.status_code}")
    print("Response:", response.text)
    
except Exception as e:
    print(f"\nError: {str(e)}")
