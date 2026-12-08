import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


if not api_key:
    print("GEMINI_API_KEY is missing")
else:
    try:
        client = genai.Client(api_key=api_key)


        response = client.models.generate_content(
            model=model,
            contents="Reply only: Gemini is working"
        )
        
        

        print("SUCCESS!")
        print(response.text)


    except Exception as e:
        print("GEMINI Error:", e)