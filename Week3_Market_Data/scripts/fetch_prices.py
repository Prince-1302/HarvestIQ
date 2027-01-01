import os
import json
import requests
from pathlib import Path

api_key = os.getenv("CEDA_API_KEY")

if not api_key:
    raise RuntimeError("CEDA_API_KEY is missing.")

url = "https://api.ceda.ashoka.edu.in/v1/agmarknet/prices"

headers = {
    "accept": "application/json",
    "Content-Type": "application/json",
    "Authorization": f"Bearer {api_key}"
}

payload = {
    "commodity_id": 1,
    "state_id": 8,
    "district_id": [104],
    "market_id": [255, 3149],
    "from_date": "2025-03-01",
    "to_date": "2025-06-01"
}

response = requests.post(
    url,
    headers=headers,
    json=payload,
    timeout=60
)

print("HTTP Status:", response.status_code)
response.raise_for_status()

result = response.json()

output_dir = Path(__file__).resolve().parents[1] / "outputs"
output_file = output_dir / "ceda_prices_example_test.json"

with output_file.open("w", encoding="utf-8") as file:
    json.dump(result, file, indent=4)

data = result.get("output", {}).get("data", [])

print("Message:", result.get("output", {}).get("message"))
print("Records returned:", len(data))
print("Response preview:")
print(json.dumps(data[:5], indent=4))
