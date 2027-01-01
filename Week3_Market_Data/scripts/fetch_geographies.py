import os
import json
import requests
from pathlib import Path

api_key = os.getenv("CEDA_API_KEY")

if not api_key:
    raise RuntimeError("CEDA_API_KEY is missing.")

url = "https://api.ceda.ashoka.edu.in/v1/agmarknet/geographies"

headers = {
    "accept": "application/json",
    "Authorization": f"Bearer {api_key}"
}

response = requests.get(url, headers=headers, timeout=30)

print("HTTP Status:", response.status_code)
response.raise_for_status()

result = response.json()

output_dir = Path(__file__).resolve().parents[1] / "outputs"
output_dir.mkdir(parents=True, exist_ok=True)

output_file = output_dir / "geographies.json"

with output_file.open("w", encoding="utf-8") as file:
    json.dump(result, file, indent=4)

print("Geography reference data saved successfully.")
print("Response preview:")
print(json.dumps(result, indent=4)[:3000])
