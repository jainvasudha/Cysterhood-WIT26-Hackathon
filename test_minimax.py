import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("MINIMAX_API_KEY")
group_id = os.getenv("MINIMAX_GROUP_ID")

print(f"API KEY: '{api_key}'")
print(f"GROUP ID: '{group_id}'")
print(f"KEY length: {len(api_key) if api_key else 0}")

# 直接调 MiniMax API
url = f"https://api.minimax.chat/v1/text/chatcompletion_v2"

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

body = {
    "model": "abab6.5-chat",
    "messages": [{
        "role": "user",
        "content": "hello"
    }]
}

resp = requests.post(url, headers=headers, json=body)
print(f"\nStatus: {resp.status_code}")
print(f"Response: {resp.json()}")
