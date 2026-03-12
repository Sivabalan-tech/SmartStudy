import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure the API key
API_KEY = os.getenv("GOOGLE_API_KEY")
if not API_KEY:
    raise RuntimeError("Missing GOOGLE_API_KEY in environment (.env).")

genai.configure(api_key=API_KEY)

# Test the API connection
try:
    # List available models
    print("Testing API connection...")
    models = genai.list_models()
    print("\nAvailable models:")
    for m in models:
        print(f"- {m.name} (supports generate_content: {'generateContent' in m.supported_generation_methods})")
    
    # Test a simple generation
    print("\nTesting text generation...")
    model = genai.GenerativeModel('gemini-1.0-pro')
    response = model.generate_content("Say hello!")
    print(f"Response: {response.text}")
    
except Exception as e:
    print(f"\nError: {str(e)}")
    if hasattr(e, 'status_code'):
        print(f"Status code: {e.status_code}")
    if hasattr(e, 'details'):
        print(f"Details: {e.details}")
