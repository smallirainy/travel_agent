import os
from dotenv import load_dotenv

load_dotenv()

api_base_url = os.getenv("API_BASE_URL")
api_key = os.getenv("API_KEY")

if not api_base_url:
    raise ValueError("Your url goes wrong")
if not api_key:
    raise ValueError("Your api key goes wrong")