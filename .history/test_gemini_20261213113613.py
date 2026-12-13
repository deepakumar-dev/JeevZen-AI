
import os
from dotenv import load_dotenv
from google import genai

# Load API key
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found. Check your .env file.")

# Initialize Gemini client
client = genai.Client(api_key=api_key)

print("Connecting to Gemini AI...")

try:
    response = client.interactions.create(
        model="gemini-3.5-flash-lite",
        input="Explain digital scams in simple English."
    )

    print("\nJeevShield AI - Gemini Connection Test")
    print("=" * 45)
    print(response.output_text)
    print("\nGemini connection successful!")

except Exception as error:
    print("\nGemini connection failed.")
    print("Error:", error)
