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

ludhiana_markets = [
    1595, 1748, 4420, 8227, 8229, 4421,
    4404, 4428, 1596, 1599, 1747, 1746,
    638, 1598, 4437, 237, 8232, 238,
    2886, 1597, 8228, 639, 1600, 2887
]

payload = {
    "commodity_id": 1,
    "state_id": 3,
    "district_id": [41],
    "market_id": ludhiana_markets,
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
output_file = output_dir / "wheat_all_ludhiana_markets_2025.json"

with output_file.open("w", encoding="utf-8") as file:
    json.dump(result, file, indent=4)

data = result.get("output", {}).get("data", [])

print("Message:", result.get("output", {}).get("message"))
print("Total records:", len(data))

print("\nRecords by market ID:")

counts = {}
for row in data:
    market_id = row.get("market_id")
    counts[market_id] = counts.get(market_id, 0) + 1

for market_id, count in sorted(counts.items()):
    print(f"Market ID {market_id}: {count} records")

print("\nFirst five records:")
print(json.dumps(data[:5], indent=4))
