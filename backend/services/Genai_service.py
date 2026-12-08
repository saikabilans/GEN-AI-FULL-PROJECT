import os
import time


from dotenv import load_dotenv
from google import genai


load_dotenv()


API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing in .env file")


client = genai.Client(api_key=API_KEY)

def ask_gemini(message: str):
    max_attempts = 3

    for attempt in range(max_attempts):

        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=message
            )

            return {
                "status": "success",
                "response": response.text
            }


        except Exception as e:


            error_message = str(e)


            is_temporary_error = (
                "503" in error_message
                or "UNAVAILABLE" in error_message
                or "high demand" in error_message.lower()
            )


            if is_temporary_error and attempt < max_attempts - 1:
                wait_time = 2 ** (attempt + 1)
                time.sleep(wait_time)
                continue


            return {
                "status": "error",
                "message": error_message
            }