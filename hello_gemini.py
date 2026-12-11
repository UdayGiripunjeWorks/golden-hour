"""
Stage 0 test: make ONE call to Gemini and print the reply.
If this works, your Python, libraries and API key are all set up correctly.

Run it with:  python hello_gemini.py
"""

import os
import sys

from dotenv import load_dotenv
from google import genai

# 1. Read the .env file and put its values into environment variables.
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
model_name = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

# 2. Stop early with a clear message if the key is missing.
if not api_key or api_key == "paste-your-key-here":
    print("No API key found. Create a .env file (copy .env.example) and paste your key in it.")
    sys.exit(1)

# 3. Create the client - the object that talks to Google's servers.
client = genai.Client(api_key=api_key)

# 4. Send one question and print the answer.
try:
    response = client.models.generate_content(
        model=model_name,
        contents="In one short sentence each, in English, Hindi and Marathi: "
                 "what is the cyber fraud helpline number in India?",
    )
    print(f"Model: {model_name}\n")
    print(response.text)

except Exception as error:
    message = str(error)
    print(f"The call failed: {message}\n")

    if "503" in message or "UNAVAILABLE" in message:
        # Google's servers are busy. Your key and code are fine.
        print("Gemini is busy right now. Wait a minute and run again,")
        print("or switch GEMINI_MODEL in .env to another model, e.g. gemini-3.5-flash.")
    else:
        # Probably a wrong model name: show which Flash models this key can use.
        print("Models available to your key (look for one with 'flash' in the name):")
        for model in client.models.list():
            if "flash" in model.name:
                print("  ", model.name.replace("models/", ""))
        print("\nPut one of these names in GEMINI_MODEL in your .env file and run again.")
