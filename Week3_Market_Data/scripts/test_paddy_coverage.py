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

markets = [
    1595, 1748, 4420, 8227, 8229, 4421,
    4404, 4428, 1596, 1599, 1747, 1746,
    638, 1598, 4437, 237, 8232, 238,
    2886, 1597, 8228, 639, 1600, 2887
]

commodities = {
    2: "common_paddy",
    414: "basmati_paddy"
}

output_dir = Path(__file__).resolve().parents[1] / "outputs"
output_dir.mkdir(parents=True, exist_ok=True)

for commodity_id, commodity_name in commodities.items():
    payload = {
        "commodity_id": commodity_id,
        "state_id": 3,
        "district_id": [41],
        "market_id": markets,
        "from_date": "2025-03-01",
        "to_date": "2025-06-01"
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=60
    )

    print(f"\n--- {commodity_name} ---")
    print("HTTP Status:", response.status_code)
    response.raise_for_status()

    result = response.json()
    data = result.get("output", {}).get("data", [])

    output_file = output_dir / f"{commodity_name}_all_ludhiana_markets_2025.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(result, file, indent=4)

    print("Message:", result.get("output", {}).get("message"))
    print("Total records:", len(data))

    counts = {}
    for row in data:
        market_id = row.get("market_id")
        counts[market_id] = counts.get(market_id, 0) + 1

    print("Records by market ID:")
    for market_id, count in sorted(counts.items()):
        print(f"Market ID {market_id}: {count} records")

    print("Khanna (237) records:", counts.get(237, 0))
