import requests, os
from dotenv import load_dotenv
load_dotenv(".env")

API_KEY = os.getenv("UPSTOX_API_KEY")
API_SECRET = os.getenv("UPSTOX_API_SECRET")
REFRESH_TOKEN = os.getenv("UPSTOX_REFRESH_TOKEN")

url = "https://api.upstox.com/v2/login/refresh-token"
headers = {"accept": "application/json", "Content-Type": "application/json"}
payload = {"apiKey": API_KEY, "apiSecret": API_SECRET, "refreshToken": REFRESH_TOKEN}

print("Refreshing Upstox access token...")
r = requests.post(url, headers=headers, json=payload)
print("Response:", r.status_code, r.text)
