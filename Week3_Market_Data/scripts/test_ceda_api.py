import os
import requests

api_key = os.getenv("CEDA_API_KEY")

if not api_key:
    raise RuntimeError("CEDA_API_KEY environment variable is missing.")

url = "https://api.ceda.ashoka.edu.in/v1/agmarknet/commodities"

headers = {
    "accept": "application/json",
    "Authorization": f"Bearer {api_key}"
}

response = requests.get(url, headers=headers, timeout=30)

print("HTTP Status:", response.status_code)

if response.ok:
    print("API connection successful!")
    print("Response:")
    print(response.json())
else:
    print("API request failed.")
    print(response.text[:1000])
