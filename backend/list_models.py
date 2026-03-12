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

try:
    print("Available models:")
    for model in genai.list_models():
        print(f"Model: {model.name}")
        print(f"  - Display Name: {model.display_name}")
        print(f"  - Description: {model.description}")
        print(f"  - Supported Methods: {model.supported_generation_methods}")
        print("-" * 40)
        
except Exception as e:
    print(f"Error: {str(e)}")
