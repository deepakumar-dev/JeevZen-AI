import os
from dotenv import load_dotenv
from google import genai

# Load environment variables from .env
load_dotenv()

# Get Gemini API key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError(
        "Gemini API key not found. Please check your .env file."
    )

# Initialize Gemini client
client = genai.Client(api_key=api_key)

print("\nJeevZen AI - Gemini Connection Test")
print("=" * 45)
print("Connecting to Gemini AI...")

try:
    response = client.interactions.create(
        model="gemini-3.5-flash-lite",
        input="Explain digital scams in simple English."
    )

    print("\nGemini Response:")
    print("-" * 45)
    print(response.output_text)

    print("\nGemini connection successful!")

except Exception as error:
    print("\nGemini connection failed.")
    print("Error:", error)