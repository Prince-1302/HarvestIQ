import os
import json
import requests
from pathlib import Path

api_key = os.getenv("CEDA_API_KEY")

if not api_key:
    raise RuntimeError("CEDA_API_KEY is missing.")

url = "https://api.ceda.ashoka.edu.in/v1/agmarknet/markets"

headers = {
    "accept": "application/json",
    "Content-Type": "application/json",
    "Authorization": f"Bearer {api_key}"
}

commodities = {
    1: "Wheat",
    2: "Paddy_Common",
    414: "Paddy_Basmati"
}

output_dir = Path(__file__).resolve().parents[1] / "outputs"
output_dir.mkdir(parents=True, exist_ok=True)

for commodity_id, commodity_name in commodities.items():

    payload = {
        "commodity_id": commodity_id,
        "state_id": 3,
        "district_id": 41,
        "indicator": "price"
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=30
    )

    print(f"\nChecking: {commodity_name}")
    print("HTTP Status:", response.status_code)

    response.raise_for_status()
    result = response.json()

    output_file = output_dir / f"{commodity_name.lower()}_markets_ludhiana.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(result, file, indent=4)

    markets = result.get("output", {}).get("data", [])

    khanna = [
        market for market in markets
        if market.get("market_name", "").strip().lower() == "khanna"
    ]

    if khanna:
        print("Khanna found:", khanna)
    else:
        print("Khanna not found for this commodity.")

print("\nMarket verification completed.")
