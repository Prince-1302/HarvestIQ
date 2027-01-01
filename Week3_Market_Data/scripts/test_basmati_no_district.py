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
    "commodity_id": 414,
    "state_id": 3,
    "market_id": [237],
    "from_date": "2025-12-02",
    "to_date": "2026-01-08"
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
data = result.get("output", {}).get("data", [])

output_dir = Path(__file__).resolve().parents[1] / "outputs"
output_file = output_dir / "basmati_khanna_no_district_filter.json"

with output_file.open("w", encoding="utf-8") as file:
    json.dump(result, file, indent=4)

print("Message:", result.get("output", {}).get("message"))
print("Total records:", len(data))
print("Records:", json.dumps(data[:10], indent=4))
